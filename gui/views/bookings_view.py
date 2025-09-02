from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox, QLabel, QFileDialog
from PySide6.QtCharts import QChart, QChartView, QPieSeries
from PySide6.QtGui import QColor, QFont
from PySide6.QtCore import Qt
import csv


class BookingsView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle("My Bookings")
        self.resize(750, 550)

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # --- כותרת ראשית ---
        title = QLabel("📑 My Bookings Overview")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # --- כפתורים עליונים ---
        refresh_btn = QPushButton("🔄 Refresh Bookings")
        refresh_btn.clicked.connect(self._load_bookings)
        layout.addWidget(refresh_btn)

        cancel_btn = QPushButton("❌ Cancel Selected Booking")
        cancel_btn.clicked.connect(self._cancel_booking)
        layout.addWidget(cancel_btn)

        export_btn = QPushButton("📤 Export to CSV")
        export_btn.clicked.connect(self._export_to_csv)
        layout.addWidget(export_btn)

        # --- טבלה להזמנות ---
        self.table = QTableWidget()
        self.table.setStyleSheet(
            """
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #cccccc;
                gridline-color: #cccccc;
                font-size: 13px;
            }
            QHeaderView::section {
                background-color: #1976d2;
                color: white;
                font-weight: bold;
                padding: 4px;
            }
            """
        )
        layout.addWidget(self.table)

        # --- כותרת גרף ---
        chart_label = QLabel("📊 Bookings by Status")
        chart_label.setFont(QFont("Arial", 14, QFont.Bold))
        chart_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(chart_label)

        # --- תרשים עוגה להזמנות לפי סטטוס ---
        self.chart_view = QChartView()
        layout.addWidget(self.chart_view)

        self.setLayout(layout)

        self._load_bookings()

    def _load_bookings(self):
        user_id = self.controller.current_user["id"]
        try:
            resp = self.controller._authorized_get(f"/queries/bookings/{user_id}")
            if resp.status_code == 200:
                bookings = resp.json()["bookings"]
                self.table.setRowCount(len(bookings))
                self.table.setColumnCount(3)
                self.table.setHorizontalHeaderLabels(["Booking ID", "Flight ID", "Status"])

                status_count = {"active": 0, "cancelled": 0}

                for row, b in enumerate(bookings):
                    self.table.setItem(row, 0, QTableWidgetItem(str(b["id"])))
                    self.table.setItem(row, 1, QTableWidgetItem(str(b["flight_id"])))
                    self.table.setItem(row, 2, QTableWidgetItem(b["status"]))

                    status_count[b["status"]] = status_count.get(b["status"], 0) + 1

                # תרשים עוגה
                series = QPieSeries()
                for status, count in status_count.items():
                    if count > 0:
                        slice = series.append(status.capitalize(), count)
                        if status == "active":
                            slice.setBrush(QColor("#1E90FF"))  # כחול כהה
                        elif status == "cancelled":
                            slice.setBrush(QColor("#87CEFA"))  # כחול בהיר

                chart = QChart()
                chart.addSeries(series)
                chart.setTitle("Bookings Distribution")
                chart.legend().setVisible(True)
                chart.legend().setAlignment(Qt.AlignBottom)

                self.chart_view.setChart(chart)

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
            resp = self.controller._authorized_post(f"/queries/bookings/{booking_id}/cancel")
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

        try:
            with open(path, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                headers = [self.table.horizontalHeaderItem(i).text() for i in range(self.table.columnCount())]
                writer.writerow(headers)

                for row in range(self.table.rowCount()):
                    row_data = []
                    for col in range(self.table.columnCount()):
                        item = self.table.item(row, col)
                        row_data.append(item.text() if item else "")
                    writer.writerow(row_data)

            QMessageBox.information(self, "Export", f"Bookings exported successfully to {path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export: {e}")

    def refresh_bookings(self):  # 👈 לשימוש ב־FlightsView
        self._load_bookings()
