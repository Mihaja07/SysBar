from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QProgressBar, QHBoxLayout, QVBoxLayout, QComboBox, QCheckBox
from PyQt5.QtCore import Qt, QThread, QSize, QPoint, QTimer
from PyQt5.QtGui import QIcon, QPixmap
from vec2d  import Vec2D
from poll import Poll
import sys
import data

class GameBar(QWidget):
    def __init__(self, app:QApplication):
        super().__init__()
        self.app = app
        self.data = data.Data()
        self.data.get("font-size", 10)
        self.data.get("theme", "default")
        self.minimal_mode_is_on = False
        self.menu_is_showing = False
        self.animation_speed = 10
        self.margin = 5
        self.previous_direction = "up"
        self.initUI()
        self.ApplyStyle()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)    #Transparency
        self.setWindowIcon(QIcon("images/icon.ico"))
        self.show()
        self.start()
        self.position = Vec2D(point=self.mapToGlobal(QPoint(0, 0)))
        self.timer.start(self.animation_speed)
        self._drag_pos = None
    
    def ApplyStyle(self):
        top = self.previous_direction == "up"
        try:
            with open(self.data.get("theme")+".qss", "r") as file:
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
                style = style.replace("menuborder", str(border))
                style = style.replace("blocborder", str(blocborder))
                style = style.replace("chunkmargin", str(margin))
                style = style.replace("chunkborder", str(chunkborder))
                self.setStyleSheet(style)
        except FileNotFoundError:
            pass
    
    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(self.margin)
        layout.setContentsMargins(self.margin, self.margin, self.margin, self.margin)

        self.bottom_menu = self.create_menu_UI()
        self.top_menu = self.create_menu_UI()
        self.bottom_menu.hide()
        self.top_menu.hide()

        layout.addWidget(self.top_menu)
        layout.addWidget(self.create_main_UI())
        layout.addWidget(self.bottom_menu)

        self.show_RAM(self.data.get("show_ram"))
        self.show_CPU(self.data.get("show_cpu"))
        self.show_GPU(self.data.get("show_gpu"))
        self.theme_cbx.setCurrentText(self.data.get("theme", "default"))
    
    def create_main_UI(self):
        self.main_container = QWidget(self)
        self.main_container.setObjectName("bg")
        layout = QHBoxLayout(self.main_container)
        layout.setSpacing(3)
        layout.setContentsMargins(3, 3, 3, 3)

        self.cpu = QProgressBar()
        self.cpu.setFormat("0%")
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
        self.menu_btn = QPushButton()
        self.menu_btn.clicked.connect(self.show_menu)
        self.close_btn = QPushButton()
        self.close_btn.clicked.connect(self.close)

        self.setButtonIcon()
        self.timer = QTimer()
        self.timer.timeout.connect(self.snapWindowToEdge)

        self.cpu_lb = QLabel("CPU")
        self.cpu_lb.setObjectName("cpu")
        self.gpu_lb = QLabel("GPU")
        self.gpu_lb.setObjectName("gpu")
        self.ram_lb = QLabel("RAM")
        self.ram_lb.setObjectName("ram")

        layout.addWidget(self.zoom_out_btn)
        layout.addWidget(self.zoom_in_btn)
        layout.addWidget(self.menu_btn)
        layout.addWidget(self.close_btn)
        layout.addWidget(self.cpu_lb)
        layout.addWidget(self.cpu)
        layout.addWidget(self.gpu_lb)
        layout.addWidget(self.gpu)
        layout.addWidget(self.ram_lb)
        layout.addWidget(self.ram)

        return self.main_container
    
    def create_menu_UI(self):
        self.menu_container = QWidget(self)
        self.menu_container.setObjectName("menu_bg")
        layout = QHBoxLayout(self.menu_container)
        layout.setSpacing(3)
        layout.setContentsMargins(3, 3, 3, 3)

        self.theme_cbx = QComboBox()
        self.theme_cbx.setObjectName("menu")
        self.theme_cbx.addItems(["default", "light", "dark"])
        self.theme_cbx.setCurrentText(self.data.get("theme", "default"))
        self.theme_cbx.currentTextChanged.connect(self.change_theme)
        ram_chx = QCheckBox()
        ram_chx.setObjectName("ram_chx")
        ram_chx.setChecked(self.data.get("show_ram", True))
        ram_chx.stateChanged.connect(self.show_RAM)
        cpu_chx = QCheckBox()
        cpu_chx.setObjectName("cpu_chx")
        cpu_chx.setChecked(self.data.get("show_cpu", True))
        cpu_chx.stateChanged.connect(self.show_CPU)
        gpu_chx = QCheckBox()
        gpu_chx.setObjectName("gpu_chx")
        gpu_chx.setChecked(self.data.get("show_gpu", True))
        gpu_chx.stateChanged.connect(self.show_GPU)

        lb0 = QLabel("Theme:")
        lb0.setObjectName("menu")
        lb1 = QLabel("show CPU:")
        lb1.setObjectName("cpu_menu")
        lb2 = QLabel("show GPU:")
        lb2.setObjectName("gpu_menu")
        lb3 = QLabel("show RAM:")
        lb3.setObjectName("ram_menu")

        layout.addWidget(lb0, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.theme_cbx)
        layout.addWidget(lb1, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(cpu_chx)
        layout.addWidget(lb2, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(gpu_chx)
        layout.addWidget(lb3, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(ram_chx)

        return self.menu_container
    
    def show_menu(self):
        if not self.menu_is_showing:
            if self.previous_direction == "up":
                self.bottom_menu.show()
                self.top_menu.hide()
            else:
                self.bottom_menu.hide()
                self.top_menu.show()
            self.menu_is_showing = True
        else:
            height = self.bottom_menu.height()
            self.bottom_menu.hide()
            self.top_menu.hide()
            self.menu_is_showing = False
        self.adjustSize()
        self.timer.start()

    def change_theme(self, theme):
        self.data.save("theme", theme)
        self.setButtonIcon()
        self.ApplyStyle()
    
    def zoom(self, amount):
        if self.data.get("font-size") + amount > 20 or self.data.get("font-size") + amount < 3:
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
    
    def show_CPU(self, state:bool):
        change = False
        if not state:
            self.cpu.hide()
            self.cpu_lb.hide()
            change = True
        if state:
            self.cpu.show()
            if not self.minimal_mode_is_on:
                self.cpu_lb.show()
            change = True
        if change:
            self.data.save("show_cpu", bool(state))
            for i in self.findChildren(QCheckBox, "cpu_chx"):
                i.setChecked(state)

    def show_GPU(self, state:bool):
        change = False
        if not state:
            self.gpu.hide()
            self.gpu_lb.hide()
            change = True
        if state:
            self.gpu.show()
            if not self.minimal_mode_is_on:
                self.gpu_lb.show()
            change = True
        if change:
            for i in self.findChildren(QCheckBox, "gpu_chx"):
                i.setChecked(state)
            self.data.save("show_gpu", bool(state))
        else:
            print(bool(state))
            for i in self.findChildren(QCheckBox, "gpu_chx"):
                i.setChecked(not state)

    def show_RAM(self, state:bool):
        change = False
        if not state:
            self.ram.hide()
            self.ram_lb.hide()
            change = True
        if state:
            self.ram.show()
            if not self.minimal_mode_is_on:
                self.ram_lb.show()
            change = True
        if change:
            for i in self.findChildren(QCheckBox, "ram_chx"):
                i.setChecked(state)
            self.data.save("show_ram", bool(state))

    
    def setButtonIcon(self):
        size = int(self.data.get("font-size"))
        if size < 10:
            size = 10
        if size > 18:
            size = 18
        if self.data.get("theme") == "dark":
            icon1 = QPixmap("images/minus_dark.png").scaled(size-2, size-2)
            icon2 = QPixmap("images/plus_dark.png").scaled(size-2, size-2)
            icon3 = QPixmap("images/cog_dark.png").scaled(size-2, size-2)
            icon4 = QPixmap("images/cross_dark.png").scaled(size-2, size-2)
        else:
            icon1 = QPixmap("images/minus.png").scaled(size-2, size-2)
            icon2 = QPixmap("images/plus.png").scaled(size-2, size-2)
            icon3 = QPixmap("images/cog.png").scaled(size-2, size-2)
            icon4 = QPixmap("images/cross.png").scaled(size-2, size-2)

        self.zoom_out_btn.setIcon(QIcon(icon1))
        self.zoom_in_btn.setIcon(QIcon(icon2))
        self.menu_btn.setIcon(QIcon(icon3))
        self.close_btn.setIcon(QIcon(icon4))

        self.zoom_out_btn.setIconSize(QSize(size, size))
        self.zoom_in_btn.setIconSize(QSize(size, size))
        self.menu_btn.setIconSize(QSize(size, size))
        self.close_btn.setIconSize(QSize(size, size))
    
    def start(self):
        """Start polling information"""
        self.update_thread = QThread()
        self.worker = Poll()
        self.worker.moveToThread(self.update_thread)
        self.worker.usage.connect(self.update)
        self.update_thread.started.connect(self.worker.start)
        self.update_thread.start()
    
    def update(self, res:dict):
        """Update informations on screen"""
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
            self.cpu.setFormat(str(res.get("cpu"))+"%")
            self.ram.setFormat(res.get("ram_"))
            self.gpu.setFormat(str(res.get("gpu"))+"%")

        self.ApplyStyle()
    
    def minimal_mode(self, activate=True):
        if activate:
            self.cpu_lb.hide()
            self.gpu_lb.hide()
            self.ram_lb.hide()
            self.cpu.setFormat("")
            self.ram.setFormat("")
            self.gpu.setFormat("")
        else:
            if self.data.get("show_cpu"):
                self.cpu_lb.show()
            if self.data.get("show_gpu"):
                self.gpu_lb.show()
            if self.data.get("show_ram"):
                self.ram_lb.show()
        self.minimal_mode_is_on = activate
    
    def closeEvent(self, event):
        self.worker.stop()
        self.update_thread.terminate()
        return super().closeEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            if self.menu_is_showing:
                self.show_menu()
            self.timer.stop()
        event.accept()
    
    def mouseMoveEvent(self, event):
       if event.buttons() and Qt.LeftButton and self._drag_pos is not None:
           self.move(event.globalPos() - self._drag_pos)
       event.accept()
    
    def mouseReleaseEvent(self, event):
        self.position = Vec2D(point=self.mapToGlobal(QPoint(0, 0)))
        self.timer.start(self.animation_speed)
        self._drag_pos = None
        event.accept()
    
    def snapWindowToEdge(self):
        speed = 20
        limit = .05
        screen_height = self.app.primaryScreen().size().height()
        screen_width = self.app.primaryScreen().size().width()
        height = self.height()
        width = self.width()

        if self.position.get_y() + height/2 > screen_height - self.position.get_y() + height/2:   #If snapping down
            self.previous_direction = "down"
            velocity = Vec2D(0, screen_height - self.position.get_y() - height + self.margin)
            velocity /= speed
            if velocity.length() < limit:
                velocity.set_y(limit)
            self.position += velocity

        elif self.position.get_y() + height/2 <= screen_height - self.position.get_y() + height/2:  #If snapping up
            self.previous_direction = "up"
            velocity = Vec2D(0, self.position.get_y() + self.margin)
            velocity /= speed
            if velocity.length() < limit:
                velocity.set_y(limit)
            self.position -= velocity

        #If vertical position is out of screen
        if self.position.get_y() <= - self.margin:
            self.timer.stop()
            self.position.set_y(-self.margin)
        elif self.position.get_y() + height >= screen_height + self.margin:
            self.timer.stop()
            self.position.set_y(screen_height - height + self.margin)
        #If horizontal position is out of screen
        if self.position.get_x() < 0:
            self.position.set_x(-self.margin)
        elif self.position.get_x()+width > screen_width:
            self.position.set_x(screen_width - width + self.margin)
        
        self.move(self.position.toQpoint())
    

if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = GameBar(app)

    sys.exit(app.exec())