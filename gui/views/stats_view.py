from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QMessageBox
from PySide6.QtCharts import QChart, QChartView, QBarSeries, QBarSet, QBarCategoryAxis
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class StatsView(QWidget):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle("Flights Statistics")
        self.resize(700, 500)

        layout = QVBoxLayout()

        title = QLabel("📊 System Statistics")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.chart_view = QChartView()
        layout.addWidget(self.chart_view)

        self.setLayout(layout)

        self._load_stats()

    def _load_stats(self):
        try:
            resp = self.controller._authorized_get("/queries/manager/stats")
            if resp.status_code == 200:
                data = resp.json()

                # בניית סט נתונים
                stats = {
                    "Flights": data.get("flights_count", 0),
                    "Bookings": data.get("bookings_count", 0),
                    "Users": data.get("users_count", 0),
                }

                bar_set = QBarSet("Count")
                categories = []

                for key, value in stats.items():
                    bar_set.append(value)
                    categories.append(key)

                series = QBarSeries()
                series.append(bar_set)

                chart = QChart()
                chart.addSeries(series)
                chart.setTitle("System Statistics Overview")
                chart.setAnimationOptions(QChart.SeriesAnimations)

                axis = QBarCategoryAxis()
                axis.append(categories)
                chart.createDefaultAxes()
                chart.setAxisX(axis, series)

                self.chart_view.setChart(chart)
            else:
                QMessageBox.critical(self, "Error", f"Failed to fetch stats: {resp.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
