from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QDateEdit
)
from PySide6.QtCore import QDate
import requests

API_URL = "http://127.0.0.1:8000"


class FlightsView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller

        layout = QVBoxLayout()
        self.origin = QLineEdit()
        self.origin.setPlaceholderText("Origin (e.g., TLV)")
        self.dest = QLineEdit()
        self.dest.setPlaceholderText("Destination (e.g., FCO)")

        # === לוח שנה קטן לתאריך ===
        self.date = QDateEdit()
        self.date.setCalendarPopup(True)
        self.date.setDate(QDate.currentDate())  # ברירת מחדל – היום

        search_btn = QPushButton("Search Flights")
        search_btn.clicked.connect(self._search)

        weather_btn = QPushButton("Show Weather")
        weather_btn.clicked.connect(self._show_weather)

        book_btn = QPushButton("Book Selected Flight")
        book_btn.clicked.connect(self._book_flight)

        self.table = QTableWidget()

        layout.addWidget(self.origin)
        layout.addWidget(self.dest)
        layout.addWidget(self.date)
        layout.addWidget(search_btn)
        layout.addWidget(weather_btn)
        layout.addWidget(book_btn)
        layout.addWidget(self.table)
        self.setLayout(layout)

    def _search(self):
        """Search real flights using Amadeus via backend"""
        try:
            resp = requests.get(f"{API_URL}/queries/flights", params={
                "origin": self.origin.text().strip().upper(),
                "dest": self.dest.text().strip().upper(),
                "date": self.date.date().toString("yyyy-MM-dd"),
                "adults": 1
            }, timeout=15)

            if resp.status_code == 200:
                flights = resp.json().get("flights", [])
                self.table.setRowCount(len(flights))
                self.table.setColumnCount(5)
                self.table.setHorizontalHeaderLabels([
                    "Airline", "Origin", "Dest", "Date", "Price (EUR)"
                ])

                if not flights:
                    QMessageBox.information(self, "Flights", "No flights found.")
                    return

                for row, f in enumerate(flights):
                    self.table.setItem(row, 0, QTableWidgetItem(f.get("airline", "")))
                    self.table.setItem(row, 1, QTableWidgetItem(f.get("origin", "")))
                    self.table.setItem(row, 2, QTableWidgetItem(f.get("dest", "")))
                    self.table.setItem(row, 3, QTableWidgetItem(f.get("date", "")))
                    self.table.setItem(row, 4, QTableWidgetItem(f"{f.get('price', 'N/A')} €"))
            else:
                QMessageBox.critical(self, "Error", f"Server error: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _show_weather(self):
        city = self.dest.text().strip()
        if not city:
            QMessageBox.warning(self, "Weather", "Please enter a destination first.")
            return

        try:
            resp = requests.get(f"{API_URL}/queries/weather/{city}")
            data = resp.json()
            if "error" in data:
                QMessageBox.warning(self, "Weather", data["error"])
            else:
                msg = (
                    f"🌍 City: {data['city']}\n"
                    f"🌡️ Temp: {data['temp']}°C\n"
                    f"🤔 Feels like: {data['feels_like']}°C\n"
                    f"☁️ Condition: {data['condition']}"
                )
                QMessageBox.information(self, "Weather", msg)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _book_flight(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Booking", "Please select a flight first.")
            return

        airline = self.table.item(selected, 0).text()
        origin = self.table.item(selected, 1).text()
        dest = self.table.item(selected, 2).text()
        date = self.table.item(selected, 3).text()
        price = self.table.item(selected, 4).text().replace(" €", "")

        # === שולפים את המשתמש שמחובר ===
        user_id = None
        if self.controller.current_user:
            user_id = self.controller.current_user.get("id")

        if not user_id:
            QMessageBox.critical(self, "Error", "No logged-in user found.")
            return

        try:
            resp = requests.post(f"{API_URL}/queries/bookings", json={
                "user_id": user_id,
                "airline": airline,
                "origin": origin,
                "dest": dest,
                "date": date,
                "price": price
            })
            if resp.status_code == 200:
                data = resp.json()
                QMessageBox.information(self, "Booking", f"Booking created! ID: {data['booking_id']}")

                if hasattr(self.controller, "bookings_view") and self.controller.bookings_view:
                    self.controller.bookings_view.refresh_bookings()
            else:
                QMessageBox.critical(self, "Booking", f"Error: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
