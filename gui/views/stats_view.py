from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
import requests
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt

API_URL = "http://127.0.0.1:8000"


class StatsView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller

        layout = QVBoxLayout()

        # Table for stats
        self.table = QTableWidget()
        layout.addWidget(self.table)

        # Pie chart for bookings by status
        self.canvas_status = FigureCanvas(plt.figure())
        layout.addWidget(self.canvas_status)

        # Bar chart for flights per destination
        self.canvas_dest = FigureCanvas(plt.figure())
        layout.addWidget(self.canvas_dest)

        self.setLayout(layout)
        self.refresh_stats()

    def refresh_stats(self):
        resp = requests.get(f"{API_URL}/queries/manager/stats")
        if resp.status_code != 200:
            return

        stats = resp.json()

        # Fill table
        self.table.setRowCount(2)
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.table.setItem(0, 0, QTableWidgetItem("Bookings"))
        self.table.setItem(0, 1, QTableWidgetItem(str(stats["bookings_count"])))
        self.table.setItem(1, 0, QTableWidgetItem("Users"))
        self.table.setItem(1, 1, QTableWidgetItem(str(stats["users_count"])))

        # Pie chart for bookings by status
        self.canvas_status.figure.clear()
        ax1 = self.canvas_status.figure.add_subplot(111)
        labels = list(stats["bookings_by_status"].keys())
        values = list(stats["bookings_by_status"].values())
        if values:
            ax1.pie(values, labels=labels, autopct="%1.1f%%")
        ax1.set_title("Bookings by Status")
        self.canvas_status.draw()

        # Bar chart for flights per destination
        self.canvas_dest.figure.clear()
        ax2 = self.canvas_dest.figure.add_subplot(111)
        dests = list(stats["flights_per_dest"].keys())
        counts = list(stats["flights_per_dest"].values())
        if counts:
            ax2.bar(dests, counts)
        ax2.set_title("Flights per Destination")
        self.canvas_dest.draw()
