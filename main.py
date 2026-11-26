from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QProgressBar, QHBoxLayout
from PyQt5.QtCore import Qt, QThread, QObject, pyqtSignal, QSize, QPoint, QTimer
from PyQt5.QtGui import QIcon, QPixmap
from res_usage import get_usage
import time
import sys
import data

class GameBar(QWidget):
    def __init__(self, screen_size:QSize):
        super().__init__()
        self.screen_size = screen_size
        self.data = data.Data()
        self.data.get("font-size", 10)
        self.animation_speed = 10
        self.initUI()
        self.ApplyStyle(self.data.get("font-size"))
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.show()
        self.start()
        self._drag_pos = None
    
    def ApplyStyle(self, font:int):
        try:
            with open("style.qss", "r") as file:
                self.setStyleSheet(file.read().replace("//-//", str(font)))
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
        self.cpu.setObjectName("cpu")
        self.cpu.setValue(0)
        self.ram = QProgressBar()
        self.ram.setObjectName("ram")
        self.ram.setValue(0)
        self.gpu = QProgressBar()
        self.gpu.setObjectName("gpu")
        self.gpu.setValue(0)
        self.zoom_out_btn = QPushButton()
        self.zoom_out_btn.clicked.connect(lambda: self.zoom(-1))
        self.zoom_in_btn = QPushButton()
        self.zoom_in_btn.clicked.connect(lambda: self.zoom(1))
        self.close_btn = QPushButton()
        self.close_btn.clicked.connect(self.close)

        self.setButtonIcon(self.data.get("font-size"))
        self.timer = QTimer()
        self.timer.timeout.connect(self.snapWindowToEdge)

        self.c_layout.addWidget(self.zoom_out_btn)
        self.c_layout.addWidget(self.zoom_in_btn)
        self.c_layout.addWidget(self.close_btn)
        self.c_layout.addWidget(QLabel("CPU"))
        self.c_layout.addWidget(self.cpu)
        self.c_layout.addWidget(QLabel("GPU"))
        self.c_layout.addWidget(self.gpu)
        self.c_layout.addWidget(QLabel("RAM"))
        self.c_layout.addWidget(self.ram)

        layout.addWidget(self.container)

        self.timer.start(self.animation_speed)
    
    def zoom(self, amount):
        if self.data.get("font-size") + amount > 20 or self.data.get("font-size") + amount < 5:
            return
        font_size = self.data.get("font-size")
        font_size += amount
        font_size = int(font_size)
        self.data.save("font-size", font_size)
        self.ApplyStyle(font_size)
        self.adjustSize()
        self.setButtonIcon(font_size)
    
    def setButtonIcon(self, size):
        size = int(size)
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
        self.cpu.setValue(res.get("cpu"))
        self.ram.setValue(res.get("ram"))
        self.gpu.setValue(res.get("gpu"))
    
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

        if pos.get_y() > 0 and pos.get_y()+self.container.height() < self.screen_size.height(): #If window is not on the edge
            if (pos.get_y() < self.screen_size.height() - pos.get_y()):     #If distance between top screen edge and window position is greater than the distance between bottom screen edge and window position
                velocity = pos - pos.get_y_only() / speed
                if velocity.get_y() > speed_limit:
                    pos = velocity
                else:
                    pos = pos - Vec2D(0, speed_limit)
                self.move(pos.toQpoint())
            else:
                velocity = (Vec2D(0, self.screen_size.height()) - pos.get_y_only()) / speed
                if velocity.get_y() > speed_limit:
                    pos = pos + velocity
                else:
                    pos = pos + Vec2D(0, speed_limit)
                self.move(pos.toQpoint())
        else:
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

    window = GameBar(app.primaryScreen().size())

    sys.exit(app.exec())