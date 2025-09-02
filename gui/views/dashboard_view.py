from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QHBoxLayout
from PySide6.QtGui import QIcon, QFont
from PySide6.QtCore import Qt
from gui.views.flights_view import FlightsView
from gui.views.stats_view import StatsView
from gui.views.ai_view import AIView
from gui.views.stats_chart_view import StatsChartView
import json, os


def load_translations():
    path = os.path.join(os.path.dirname(__file__), "..", "assets", "i18n.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class DashboardView(QWidget):
    def __init__(self, app_controller):
        super().__init__()
        self.app_controller = app_controller

        # תרגומים
        self.translations = load_translations()
        self.lang = "en"  # ברירת מחדל אנגלית

        # כותרת חלון
        self.setWindowTitle(self.translations[self.lang]["dashboard_title"])

        # Layout ראשי
        main_layout = QVBoxLayout(self)

        # --- שורת כותרת עליונה ---
        top_bar = QHBoxLayout()

        self.label = QLabel(self.translations[self.lang]["welcome"])
        self.label.setFont(QFont("Arial", 18, QFont.Bold))
        top_bar.addWidget(self.label, alignment=Qt.AlignCenter)
        top_bar.addStretch()

        # כפתור שינוי שפה
        lang_icon_path = os.path.join(os.path.dirname(__file__), "..", "assets", "lang.png")
        self.lang_btn = QPushButton()
        self.lang_btn.setObjectName("langButton")
        self.lang_btn.setIcon(QIcon(lang_icon_path))
        self.lang_btn.setText(self.translations[self.lang]["change_lang"])
        self.lang_btn.setFixedSize(120, 28)
        self.lang_btn.clicked.connect(self.toggle_language)
        top_bar.addWidget(self.lang_btn, alignment=Qt.AlignRight)

        main_layout.addLayout(top_bar)

        # --- כפתורי ניווט ---
        self.flights_btn = QPushButton(self.translations[self.lang]["flights"])
        main_layout.addWidget(self.flights_btn)
        self.flights_btn.clicked.connect(self.show_flights)

        self.stats_btn = QPushButton(self.translations[self.lang]["stats"])
        main_layout.addWidget(self.stats_btn)
        self.stats_btn.clicked.connect(self.show_stats)

        self.ai_btn = QPushButton(self.translations[self.lang]["ai"])
        main_layout.addWidget(self.ai_btn)
        self.ai_btn.clicked.connect(self.show_ai)

        self.chart_btn = QPushButton(self.translations[self.lang]["chart"])
        main_layout.addWidget(self.chart_btn)
        self.chart_btn.clicked.connect(self.show_chart)

        # --- כפתור Users רק אם מנהל ---
        self.users_btn = None
        if self.app_controller.current_user and self.app_controller.current_user["role"] == "manager":
            self.users_btn = QPushButton(self.translations[self.lang].get("users", "Users"))
            main_layout.addWidget(self.users_btn)
            self.users_btn.clicked.connect(self.show_users)

        # --- כפתור Logout ---
        self.logout_btn = QPushButton(self.translations[self.lang]["logout"])
        self.logout_btn.setObjectName("logoutButton")
        self.logout_btn.clicked.connect(self.logout)
        main_layout.addWidget(self.logout_btn)

    def show_flights(self):
        self.flights_view = FlightsView(self.app_controller)
        self.flights_view.show()

    def show_stats(self):
        self.stats_view = StatsView(self.app_controller)
        self.stats_view.show()

    def show_ai(self):
        self.ai_view = AIView(self.app_controller)
        self.ai_view.show()

    def show_chart(self):
        # 👇 כאן התיקון – שולחים את ה־app_controller
        self.chart_view = StatsChartView(self.app_controller)
        self.chart_view.show()

    def show_users(self):
        from views.users_view import UsersView
        self.users_view = UsersView(self.app_controller)
        self.users_view.show()

    def logout(self):
        self.app_controller.show_login()
        self.close()

    def toggle_language(self):
        self.lang = "he" if self.lang == "en" else "en"
        self.update_texts()

    def update_texts(self):
        t = self.translations[self.lang]
        self.setWindowTitle(t["dashboard_title"])
        self.label.setText(t["welcome"])
        self.flights_btn.setText(t["flights"])
        self.stats_btn.setText(t["stats"])
        self.ai_btn.setText(t["ai"])
        self.chart_btn.setText(t["chart"])
        if self.users_btn:
            self.users_btn.setText(t.get("users", "Users"))
        self.logout_btn.setText(t["logout"])
        self.lang_btn.setText(t["change_lang"])
