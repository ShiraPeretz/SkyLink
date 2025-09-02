from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QLabel, QMessageBox, QPushButton, QHBoxLayout, QComboBox, QDialog, QDialogButtonBox
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
import requests

API_URL = "http://127.0.0.1:8000"


class RoleDialog(QDialog):
    """דיאלוג עם ComboBox לבחירת role"""
    def __init__(self, current_role, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Update Role")

        layout = QVBoxLayout(self)

        label = QLabel(f"Current role: {current_role}")
        layout.addWidget(label)

        self.combo = QComboBox()
        self.combo.addItems(["user", "manager"])
        self.combo.setCurrentText(current_role)
        layout.addWidget(self.combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_role(self):
        return self.combo.currentText()


class UsersView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle("👥 Users Management")
        self.resize(700, 450)

        layout = QVBoxLayout()
        title = QLabel("👥 Users Management")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # --- טבלה ---
        self.table = QTableWidget()
        layout.addWidget(self.table)

        # --- כפתורי פעולה ---
        btns = QHBoxLayout()

        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.clicked.connect(self.load_users)
        btns.addWidget(self.refresh_btn)

        self.delete_btn = QPushButton("🗑 Delete Selected User")
        self.delete_btn.clicked.connect(self.delete_user)
        btns.addWidget(self.delete_btn)

        self.update_role_btn = QPushButton("✏️ Update Role")
        self.update_role_btn.clicked.connect(self.update_role)
        btns.addWidget(self.update_role_btn)

        layout.addLayout(btns)

        self.setLayout(layout)

        # --- טוען משתמשים ---
        self.load_users()

    def _get_headers(self):
        headers = {}
        if self.controller.token:
            headers["Authorization"] = f"Bearer {self.controller.token}"
        return headers

    def load_users(self):
        """מביא את כל המשתמשים מהשרת"""
        try:
            resp = requests.get(f"{API_URL}/queries/users", headers=self._get_headers())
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

    def delete_user(self):
        """מוחק את המשתמש שנבחר"""
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Delete User", "Please select a user to delete.")
            return

        user_id = self.table.item(selected, 0).text()
        try:
            resp = requests.delete(f"{API_URL}/queries/users/{user_id}", headers=self._get_headers())
            if resp.status_code == 200:
                QMessageBox.information(self, "Delete User", f"User {user_id} deleted successfully.")
                self.load_users()
            else:
                QMessageBox.critical(self, "Error", f"Failed to delete user: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_role(self):
        """מעדכן את ה־Role של המשתמש שנבחר עם ComboBox"""
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Update Role", "Please select a user first.")
            return

        user_id = self.table.item(selected, 0).text()
        current_role = self.table.item(selected, 2).text()

        dialog = RoleDialog(current_role, self)
        if dialog.exec() == QDialog.Accepted:
            new_role = dialog.get_role()
            try:
                resp = requests.put(
                    f"{API_URL}/queries/users/{user_id}/role",
                    headers=self._get_headers(),
                    params={"role": new_role}
                )
                if resp.status_code == 200:
                    QMessageBox.information(self, "Update Role", f"User {user_id} role updated to {new_role}.")
                    self.load_users()
                else:
                    QMessageBox.critical(self, "Error", f"Failed to update role: {resp.text}")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
