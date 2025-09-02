from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox, QLabel, QFileDialog
from PySide6.QtCharts import QChart, QChartView, QPieSeries
from PySide6.QtGui import QColor, QFont
from PySide6.QtCore import Qt
import requests, csv

API_URL = "http://127.0.0.1:8000"


class BookingsView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle("My Bookings")
        self.resize(750, 550)

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("📑 My Bookings Overview")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        refresh_btn = QPushButton("🔄 Refresh Bookings")
        refresh_btn.clicked.connect(self._load_bookings)
        layout.addWidget(refresh_btn)

        cancel_btn = QPushButton("❌ Cancel Selected Booking")
        cancel_btn.clicked.connect(self._cancel_booking)
        layout.addWidget(cancel_btn)

        export_btn = QPushButton("📤 Export to CSV")
        export_btn.clicked.connect(self._export_to_csv)
        layout.addWidget(export_btn)

        self.table = QTableWidget()
        layout.addWidget(self.table)

        chart_label = QLabel("📊 Bookings by Status")
        chart_label.setFont(QFont("Arial", 14, QFont.Bold))
        chart_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(chart_label)

        self.chart_view = QChartView()
        layout.addWidget(self.chart_view)

        self.setLayout(layout)

        self._load_bookings()

    def _load_bookings(self):
        user_id = 1  # 👈 מקובע
        try:
            resp = requests.get(f"{API_URL}/queries/bookings/{user_id}")
            if resp.status_code == 200:
                bookings = resp.json()["bookings"]
                # (שאר הלוגיקה כמו שהיה אצלך...)
            else:
                QMessageBox.critical(self, "Error", f"Failed to fetch bookings: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _cancel_booking(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Cancel", "Please select a booking first.")
            return

        booking_id = self.table.item(selected, 0).text()
        try:
            resp = requests.post(f"{API_URL}/queries/bookings/{booking_id}/cancel")
            if resp.status_code == 200:
                QMessageBox.information(self, "Cancel", "Booking cancelled successfully.")
                self._load_bookings()
            else:
                QMessageBox.critical(self, "Error", f"Failed to cancel: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _export_to_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Bookings as CSV", "bookings.csv", "CSV Files (*.csv)")
        if not path:
            return
        # (שאר הקוד כמו שהיה אצלך...)
