from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCharts import QChart, QChartView, QBarSet, QBarSeries, QBarCategoryAxis
from PySide6.QtGui import QPainter
from PySide6.QtCore import Qt
import requests
import os

API_URL = os.getenv("IFN_API_URL", "http://127.0.0.1:8000")


class StatsChartView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Flights Statistics")
        layout = QVBoxLayout(self)

        # Fetch flights from API
        try:
            resp = requests.get(f"{API_URL}/queries/flights")
            data = resp.json().get("flights", [])
        except Exception as e:
            print("❌ Failed to load flights:", e)
            data = []

        # Count flights per destination
        dest_count = {}
        for flight in data:
            dest = flight["dest"]
            dest_count[dest] = dest_count.get(dest, 0) + 1

        if not dest_count:
            dest_count = {"No Data": 0}

        # Create bar set
        bar_set = QBarSet("Flights")
        categories = []
        for dest, count in dest_count.items():
            bar_set << count
            categories.append(dest)

        # Series
        series = QBarSeries()
        series.append(bar_set)

        # Chart
        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Flights per Destination")
        chart.setAnimationOptions(QChart.SeriesAnimations)

        # Axis
        axis_x = QBarCategoryAxis()
        axis_x.append(categories)
        chart.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)

        # ChartView
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)

        layout.addWidget(chart_view)
