from PySide6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QMessageBox
import requests

API_URL = "http://127.0.0.1:8000"


class LoginView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle("Login")

        layout = QVBoxLayout()

        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        layout.addWidget(self.username)

        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password)

        # כפתור Login
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self._login)
        layout.addWidget(login_btn)

        # כפתור Register
        register_btn = QPushButton("Register")
        register_btn.clicked.connect(self._register)
        layout.addWidget(register_btn)

        self.setLayout(layout)

    def _login(self):
        self.controller.login(self.username.text(), self.password.text())

    def _register(self):
        username = self.username.text()
        password = self.password.text()
        if not username or not password:
            QMessageBox.warning(self, "Register", "Please fill in both fields")
            return

        try:
            resp = requests.post(f"{API_URL}/register",
                                 json={"username": username, "password": password})
            if resp.status_code == 200:
                QMessageBox.information(self, "Register", "User registered successfully!")
            else:
                QMessageBox.critical(self, "Register", f"Error: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
