from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QProgressBar, QHBoxLayout
from PyQt5.QtCore import Qt
import sys
import data

class GameBar(QWidget):
    def __init__(self):
        super().__init__()
        self.inituUI()
        self.ApplyStyle()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.show()
        self._drag_pos = None
        self.data = data.Data()
        self.data.get("font", 10)
    
    def ApplyStyle(self):
        try:
            with open("style.qss", "r") as file:
                self.setStyleSheet(file.read())
        except FileNotFoundError:
            pass
    
    def inituUI(self):
        layout = QHBoxLayout(self)

        container = QWidget(self)
        container.setObjectName("bg")
        c_layout = QHBoxLayout(container)
        c_layout.setSpacing(3)
        c_layout.setContentsMargins(3, 3, 3, 3)

        self.cpu = QProgressBar()
        self.cpu.setValue(50)
        self.ram = QProgressBar()
        self.ram.setValue(50)
        self.gpu = QProgressBar()
        self.gpu.setValue(50)
        close_btn = QPushButton()
        close_btn.clicked.connect(self.close)

        c_layout.addWidget(QLabel("CPU"))
        c_layout.addWidget(self.cpu)
        c_layout.addWidget(QLabel("GPU"))
        c_layout.addWidget(self.gpu)
        c_layout.addWidget(QLabel("RAM"))
        c_layout.addWidget(self.ram)
        c_layout.addWidget(close_btn)

        layout.addWidget(container)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
        event.accept()
    
    def mouseMoveEvent(self, event):
       if event.buttons() and Qt.LeftButton and self._drag_pos is not None:
           self.move(event.globalPos() - self._drag_pos)
       event.accept()
    
    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)

    window = GameBar()

    sys.exit(app.exec())