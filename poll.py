from PyQt5.QtCore import pyqtSignal, QObject
from res_usage import get_usage
import time

INTERVAL = 2

class Poll(QObject):
    """Polls CPU and RAM usage"""
    usage = pyqtSignal(dict)
    def __init__(self):
        super().__init__()
        self.running = True

    def stop(self):
        self.running = False

    def start(self):
        while True:
            if not self.running:
                break

            start = time.perf_counter()

            usage = get_usage()
            self.usage.emit(usage)

            elapsed = time.perf_counter() - start

            time.sleep(max(0, INTERVAL - elapsed))