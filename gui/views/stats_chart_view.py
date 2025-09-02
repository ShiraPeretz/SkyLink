from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QMessageBox
from PySide6.QtCharts import QChart, QChartView, QPieSeries
from PySide6.QtGui import QFont, QColor, QPainter
from PySide6.QtCore import Qt
import requests
import os

API_URL = os.getenv("IFN_API_URL", "http://127.0.0.1:8000")


class StatsChartView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller  # 👈 נוסיף את ה־controller כדי לגשת ל־token
        self.setWindowTitle("Bookings by Status")
        self.resize(600, 500)

        layout = QVBoxLayout(self)

        # כותרת
        title = QLabel("📊 Bookings Distribution")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # תרשים
        self.chart_view = QChartView()
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        layout.addWidget(self.chart_view)

        # טען נתונים
        self._load_chart()

    def _load_chart(self):
        try:
            headers = {}
            if self.controller and self.controller.token:  # 👈 מוסיפים token אם יש
                headers["Authorization"] = f"Bearer {self.controller.token}"

            resp = requests.get(f"{API_URL}/queries/manager/stats", headers=headers)

            if resp.status_code != 200:
                QMessageBox.critical(self, "Error", f"Failed to fetch stats: {resp.text}")
                return

            data = resp.json()
            bookings_status = data.get("bookings_by_status", {})

            if not bookings_status:
                QMessageBox.information(self, "No Data", "No booking data available.")
                return

            # תרשים עוגה
            series = QPieSeries()
            for status, count in bookings_status.items():
                if count > 0:
                    slice_ = series.append(f"{status.capitalize()} ({count})", count)
                    if status == "active":
                        slice_.setBrush(QColor("#4CAF50"))  # ירוק
                    elif status == "cancelled":
                        slice_.setBrush(QColor("#F44336"))  # אדום
                    else:
                        slice_.setBrush(QColor("#2196F3"))  # כחול ברירת מחדל

            chart = QChart()
            chart.addSeries(series)
            chart.setTitle("Bookings by Status")
            chart.legend().setVisible(True)
            chart.legend().setAlignment(Qt.AlignBottom)

            self.chart_view.setChart(chart)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
