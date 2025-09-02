import requests
from PySide6.QtWidgets import QMessageBox

# === ייבוא כל ה־Views ===
from gui.views.dashboard_view import DashboardView
from gui.views.flights_view import FlightsView
from gui.views.stats_view import StatsView
from gui.views.stats_chart_view import StatsChartView
from gui.views.bookings_view import BookingsView
from gui.views.users_view import UsersView
from gui.views.login_view import LoginView
from gui.views.ai_view import AIView

API_URL = "http://127.0.0.1:8000"


class AppController:
    def __init__(self):
        self.token = None
        self.current_user = None

        # מצביעים לחלונות
        self.dashboard_view = None
        self.login_view = None
        self.flights_view = None
        self.users_view = None
        self.bookings_view = None
        self.stats_view = None
        self.stats_chart_view = None
        self.ai_view = None

    # === LOGIN ===
    def show_login(self):
        if self.dashboard_view:
            self.dashboard_view.close()
        self.login_view = LoginView(self)
        self.login_view.show()

    def login(self, username, password):
        try:
            # שולחים JSON כמו שהשרת שלך מצפה
            resp = requests.post(
                f"{API_URL}/login",
                json={"username": username, "password": password},
                timeout=10
            )

            if resp.status_code == 200:
                data = resp.json()
                self.token = data.get("token")
                self.current_user = data.get("user")

                if not self.token or not self.current_user:
                    QMessageBox.critical(None, "Login Failed", "Invalid server response.")
                    return

                # פתיחת דשבורד אחרי התחברות
                self.login_view.close()
                self.dashboard_view = DashboardView(self)
                self.dashboard_view.show()

            elif resp.status_code == 401:
                QMessageBox.warning(None, "Login Failed", "Invalid username or password.")
            else:
                QMessageBox.critical(None, "Login Failed", f"Server error: {resp.text}")

        except requests.exceptions.Timeout:
            QMessageBox.critical(None, "Error", "Connection to server timed out.")
        except requests.exceptions.ConnectionError:
            QMessageBox.critical(None, "Error", "Cannot connect to server. Is it running?")
        except Exception as e:
            QMessageBox.critical(None, "Error", str(e))

    def logout(self):
        self.token = None
        self.current_user = None
        if self.dashboard_view:
            self.dashboard_view.close()
        self.show_login()

    # === VIEWS MANAGEMENT ===
    def show_flights(self):
        if not self.flights_view:
            self.flights_view = FlightsView(self)
        self.flights_view.show()

    def show_users(self):
        if not self._is_manager():
            QMessageBox.warning(None, "Permission Denied", "Only managers can access Users.")
            return
        if not self.users_view:
            self.users_view = UsersView(self)
        self.users_view.show()

    def show_bookings(self):
        if not self.bookings_view:
            self.bookings_view = BookingsView(self)
        self.bookings_view.show()

    def show_stats(self):
        if not self._is_manager():
            QMessageBox.warning(None, "Permission Denied", "Only managers can access Statistics.")
            return
        if not self.stats_view:
            self.stats_view = StatsView(self)
        self.stats_view.show()

    def show_stats_chart(self):
        if not self._is_manager():
            QMessageBox.warning(None, "Permission Denied", "Only managers can access Statistics Charts.")
            return
        if not self.stats_chart_view:
            self.stats_chart_view = StatsChartView(self)
        self.stats_chart_view.show()

    def show_ai(self):
        if not self.ai_view:
            self.ai_view = AIView(self)
        self.ai_view.show()

    # === UTILS ===
    def _is_manager(self):
        return self.current_user and self.current_user.get("role") == "manager"
