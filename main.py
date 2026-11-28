from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QProgressBar, QHBoxLayout
from PyQt5.QtCore import Qt, QThread, QObject, pyqtSignal, QSize, QPoint, QTimer
from PyQt5.QtGui import QIcon, QPixmap
from res_usage import get_usage
import time
import sys
import data

class GameBar(QWidget):
    def __init__(self, app:QApplication):
        super().__init__()
        self.app = app
        self.minimal_mode_is_on = False
        self.data = data.Data()
        self.data.get("font-size", 10)
        self.animation_speed = 10
        self.initUI()
        self.ApplyStyle()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setWindowIcon(QIcon("images/icon.ico"))
        self.show()
        self.start()
        self._drag_pos = None
    
    def ApplyStyle(self, top=True):
        try:
            with open("style.qss", "r") as file:
                style = file.read()
                font = self.data.get("font-size")
                style = style.replace("fontsize", str(font))
                border = 7
                blocborder = 4
                margin = 2
                chunkborder = 3
                if font > 10:
                    border = int(font / 1.5)
                    blocborder = int(font / 1.6)
                    margin = int(font / 3.5)
                    chunkborder = int(font / 3.5)
                if self.minimal_mode_is_on:
                    self.cpu.setFixedHeight(8)
                    self.gpu.setFixedHeight(8)
                    self.ram.setFixedHeight(8)
                else:
                    self.cpu.setMinimumSize(0, 0)
                    self.cpu.setMaximumSize(1000, 1000)
                    self.gpu.setMinimumSize(0, 0)
                    self.gpu.setMaximumSize(1000, 1000)
                    self.ram.setMinimumSize(0, 0)
                    self.ram.setMaximumSize(1000, 1000)
                if top:
                    style = style.replace("borderbottom", "0")
                    style = style.replace("bordertop", str(border))
                else:
                    style = style.replace("bordertop", "0")
                    style = style.replace("borderbottom", str(border))
                style = style.replace("blocborder", str(blocborder))
                style = style.replace("chunkmargin", str(margin))
                style = style.replace("chunkborder", str(chunkborder))
                self.setStyleSheet(style)
        except FileNotFoundError:
            pass
    
    def initUI(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        self.container = QWidget(self)
        self.container.setObjectName("bg")
        self.c_layout = QHBoxLayout(self.container)
        self.c_layout.setSpacing(3)
        self.c_layout.setContentsMargins(3, 3, 3, 3)

        self.cpu = QProgressBar()
        self.cpu.setFormat("0% / 0°C")
        self.cpu.setObjectName("cpu")
        self.cpu.setValue(0)
        self.ram = QProgressBar()
        self.ram.setFormat("0 GB / 0 GB")
        self.ram.setObjectName("ram")
        self.ram.setValue(0)
        self.gpu = QProgressBar()
        self.gpu.setFormat("0%")
        self.gpu.setObjectName("gpu")
        self.gpu.setValue(0)
        self.zoom_out_btn = QPushButton()
        self.zoom_out_btn.clicked.connect(lambda: self.zoom(-1))
        self.zoom_in_btn = QPushButton()
        self.zoom_in_btn.clicked.connect(lambda: self.zoom(1))
        self.close_btn = QPushButton()
        self.close_btn.clicked.connect(self.close)

        self.setButtonIcon()
        self.timer = QTimer()
        self.timer.timeout.connect(self.snapWindowToEdge)

        self.lb1 = QLabel("CPU")
        self.lb1.setObjectName("cpu")
        self.lb2 = QLabel("GPU")
        self.lb2.setObjectName("gpu")
        self.lb3 = QLabel("RAM")
        self.lb3.setObjectName("ram")

        self.c_layout.addWidget(self.zoom_out_btn)
        self.c_layout.addWidget(self.zoom_in_btn)
        self.c_layout.addWidget(self.close_btn)
        self.c_layout.addWidget(self.lb1)
        self.c_layout.addWidget(self.cpu)
        self.c_layout.addWidget(self.lb2)
        self.c_layout.addWidget(self.gpu)
        self.c_layout.addWidget(self.lb3)
        self.c_layout.addWidget(self.ram)

        layout.addWidget(self.container)

        self.timer.start(self.animation_speed)
    
    def zoom(self, amount):
        if self.data.get("font-size") + amount > 31 or self.data.get("font-size") + amount < 3:
            return
        font_size = self.data.get("font-size")
        font_size += amount
        font_size = int(font_size)
        self.data.save("font-size", font_size)
        self.ApplyStyle()
        self.adjustSize()
        self.setButtonIcon()
        if font_size < 5:
            self.minimal_mode(True)
        else:
            self.minimal_mode(False)
    
    def setButtonIcon(self):
        size = int(self.data.get("font-size"))
        if size < 5:
            size = 5
        if size > 18:
            size = 18
        icon1 = QPixmap("images/minus.png").scaled(size-2, size-2)
        icon2 = QPixmap("images/plus.png").scaled(size-2, size-2)
        icon3 = QPixmap("images/cross.png").scaled(size-2, size-2)

        self.zoom_out_btn.setIcon(QIcon(icon1))
        self.zoom_in_btn.setIcon(QIcon(icon2))
        self.close_btn.setIcon(QIcon(icon3))

        self.zoom_out_btn.setIconSize(QSize(size, size))
        self.zoom_in_btn.setIconSize(QSize(size, size))
        self.close_btn.setIconSize(QSize(size, size))
    
    def start(self):
        self.update_thread = QThread()
        self.worker = Worker()
        self.worker.moveToThread(self.update_thread)
        self.worker.ressource.connect(self.update)
        self.update_thread.started.connect(self.worker.start)
        self.update_thread.start()
    
    def update(self, res:dict):
        minvalue = 8

        if self.data.get("font-size") > 27:
            minvalue = 23
        elif self.data.get("font-size") > 24:
            minvalue = 20
        elif self.data.get("font-size") > 20:
            minvalue = 19
        elif self.data.get("font-size") > 17:
            minvalue = 17
        elif self.data.get("font-size") > 13:
            minvalue = 14
        elif self.data.get("font-size") > 10:
            minvalue = 11
        elif self.data.get("font-size") > 7:
            minvalue = 10

        if res.get("cpu") <= minvalue and res.get("cpu") >= 1:
            self.cpu.setValue(minvalue)
        else:
            self.cpu.setValue(int(res.get("cpu")))
        if res.get("gpu") <= minvalue and res.get("gpu") >= 1:
            self.gpu.setValue(minvalue)
        else:
            self.gpu.setValue(int(res.get("gpu")))
        if res.get("ram") <= minvalue and res.get("ram") >= 1:
            self.ram.setValue(minvalue)
        else:
            self.ram.setValue(int(res.get("ram")))

        if not self.minimal_mode_is_on:
            self.cpu.setFormat(str(res.get("cpu"))+"% / "+str(res.get("cpu_temp"))+"°C")
            self.ram.setFormat(res.get("ram_"))
            self.gpu.setFormat(str(res.get("gpu"))+"%")
        self.ApplyStyle(top=self.previous_direction == "up")
    
    def minimal_mode(self, activate=True):
        if activate:
            self.lb1.hide()
            self.lb2.hide()
            self.lb3.hide()
            self.cpu.setFormat("")
            self.ram.setFormat("")
            self.gpu.setFormat("")
        else:
            self.lb1.show()
            self.lb2.show()
            self.lb3.show()
        self.minimal_mode_is_on = activate
    
    def closeEvent(self, event):
        self.worker.stop()
        self.update_thread.terminate()
        return super().closeEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            self.timer.stop()
        event.accept()
    
    def mouseMoveEvent(self, event):
       if event.buttons() and Qt.LeftButton and self._drag_pos is not None:
           self.move(event.globalPos() - self._drag_pos)
       event.accept()
    
    def mouseReleaseEvent(self, event):
        self.timer.start(self.animation_speed)
        self._drag_pos = None
        event.accept()
    
    def snapWindowToEdge(self):
        pos = Vec2D(point=self.mapToGlobal(QPoint(0,0)))
        speed = 10
        speed_limit = .01
        screen_size = self.app.primaryScreen().size()

        if pos.get_y() > 0 and pos.get_y()+self.container.height() < screen_size.height(): #If window is not on the edge
            if (pos.get_y() < screen_size.height() - pos.get_y()):     #If distance between top screen edge and window position is greater than the distance between bottom screen edge and window position
                velocity = pos - pos.get_y_only() / speed
                if velocity.get_y() > speed_limit:
                    pos = velocity
                else:
                    pos = pos - Vec2D(0, speed_limit)
                self.move(pos.toQpoint())
                self.previous_direction = "up"
            else:
                velocity = (Vec2D(0, screen_size.height()) - pos.get_y_only()) / speed
                if velocity.get_y() > speed_limit:
                    pos = pos + velocity
                else:
                    pos = pos + Vec2D(0, speed_limit)
                self.move(pos.toQpoint())
                self.previous_direction = "down"
        else:
            self.ApplyStyle(top=self.previous_direction == "up")
            self.timer.stop()


class Worker(QObject):
    ressource = pyqtSignal(dict)
    def __init__(self):
        super().__init__()
        self.WAIT = 1.75
        self.running = True

    def stop(self):
        self.running = False

    def start(self):
        while True:
            if not self.running:
                break

            start = time.perf_counter()

            usage = get_usage()
            self.ressource.emit(usage)

            elapsed = time.perf_counter() - start

            time.sleep(max(0, self.WAIT - elapsed))

class Vec2D:
    def __init__(self, x=0, y=0, point:QPoint = None):
        if point:
            self.x = point.x()
            self.y = point.y()
        else:
            self.x = x
            self.y = y
    
    def toQpoint(self):
        return QPoint(int(self.x), int(self.y))

    def get_x(self):
        return self.x
    
    def get_y(self):
        return self.y

    def get_y_only(self):
        return Vec2D(0, self.y)
    
    def length(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def __add__(self, vec):
        return Vec2D(self.x + vec.get_x(), self.y + vec.get_y())

    def __sub__(self, vec):
        return Vec2D(self.x - vec.get_x(), self.y - vec.get_y())
    
    def __truediv__(self, x):
        return Vec2D(self.x / x, self.y / x)

    def __str__(self):
        return f"x: {self.x}, y: {self.y}"
    

if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = GameBar(app)

    sys.exit(app.exec())