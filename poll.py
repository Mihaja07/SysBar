from PyQt5.QtCore import pyqtSignal, QObject
from res_usage import get_usage
import traceback
import time

INTERVAL = 2

class Poll(QObject):
    """Polls CPU, GPU and RAM usage"""
    usage = pyqtSignal(dict)
    def __init__(self):
        super().__init__()
        self.running = True

    def stop(self):
        self.running = False

    def start(self):
        while True:
            try:
                if not self.running:
                    break

                start = time.perf_counter()

                usage = get_usage()
                self.usage.emit(usage)

                elapsed = time.perf_counter() - start

                time.sleep(max(0, INTERVAL - elapsed))
            except Exception as e:
                try:
                    with open("Error_log.txt", "a") as file:
                        file.write("\n\n")
                        file.write(traceback.format_exc())
                        file.write("\n\n")
                except:
                    pass
                print("\nAn error has occured, saved in Error_log.txt:\n")
                raise e