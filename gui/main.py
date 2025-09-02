from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QIcon
import sys, os
from gui.controllers.app_controller import AppController



def load_styles(app: QApplication):
    qss_path = os.path.join(os.path.dirname(__file__), "assets", "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    app.setFont(QFont("Arial", 12))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon())  # בלי לוגו מותאם כרגע
    load_styles(app)
    controller = AppController()
    controller.show_login()
    sys.exit(app.exec())
