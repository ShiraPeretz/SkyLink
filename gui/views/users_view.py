from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QLabel, QMessageBox
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
import requests

API_URL = "http://127.0.0.1:8000"

class UsersView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle("👥 Users Management")
        self.resize(500, 400)

        layout = QVBoxLayout()
        title = QLabel("👥 Users")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.table = QTableWidget()
        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_users()

    def load_users(self):
        try:
            resp = requests.get(f"{API_URL}/queries/users")
            if resp.status_code == 200:
                users = resp.json()["users"]
                self.table.setRowCount(len(users))
                self.table.setColumnCount(3)
                self.table.setHorizontalHeaderLabels(["ID", "Username", "Role"])
                for i, u in enumerate(users):
                    self.table.setItem(i, 0, QTableWidgetItem(str(u["id"])))
                    self.table.setItem(i, 1, QTableWidgetItem(u["username"]))
                    self.table.setItem(i, 2, QTableWidgetItem(u["role"]))
            else:
                QMessageBox.critical(self, "Error", f"Failed to fetch users: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
