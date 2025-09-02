from PySide6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QTextEdit
import requests

API_URL = "http://127.0.0.1:8000"

class AIView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller

        layout = QVBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Ask the AI Advisor...")
        self.output = QTextEdit()
        self.output.setReadOnly(True)

        ask_btn = QPushButton("Ask")
        ask_btn.clicked.connect(self._ask)

        layout.addWidget(self.input)
        layout.addWidget(ask_btn)
        layout.addWidget(self.output)
        self.setLayout(layout)

    def _ask(self):
        question = self.input.text()
        resp = requests.post(f"{API_URL}/rag/ask", json={"question": question})
        if resp.status_code == 200:
            self.output.setText(resp.json()["answer"])
        else:
            self.output.setText("Error contacting AI Advisor")
