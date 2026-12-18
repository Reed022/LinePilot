from PySide6.QtWidgets import QApplication
from main_window import MainWindow
from settings import load_settings
import sys

app = QApplication(sys.argv)

# initial settings load
settings = load_settings()

window = MainWindow(settings)
window.show()

app.exec()

