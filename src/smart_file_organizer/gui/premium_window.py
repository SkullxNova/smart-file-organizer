from PySide6.QtWidgets import QFrame, QLabel, QScrollArea, QVBoxLayout

from smart_file_organizer.gui.charts import DoughnutChart
from smart_file_organizer.gui.main_window import SmartFileOrganizerWindow
from smart_file_organizer.gui.styles import APP_STYLE

PREMIUM_STYLE = """
QMainWindow, QStackedWidget, QWidget { background-color: #060A12; }
QLabel, QCheckBox { background: transparent; }
QFrame#Sidebar, QFrame#Sidebar QLabel { background-color: #0A1020; }
QFrame#Sidebar QPushButton:checked {
    background-color: #10264A; color: #67E8F9;
    border: 1px solid #10264A; border-left: 3px solid #22D3EE;
}
QFrame#ContentCard {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #111C33, stop:1 #0B1222);
    border: 1px solid #1E3A66; border-radius: 14px;
}
QFrame#ContentCard:hover { border-color: #22D3EE; }
QLabel#CardValue { font-size: 18pt; }
QTableWidget { background-color: #0A1120; border-color: #1E3A66; }
"""


class PremiumWindow(SmartFileOrganizerWindow):
    """Adds the premium theme and analytics to the main window."""

    def __init__(self):
        super().__init__()
        self.setStyleSheet(APP_STYLE + PREMIUM_STYLE)

        page = self.pages.widget(0)
        card = QFrame()
        card.setObjectName("ContentCard")
        card_layout = QVBoxLayout(card)
        title = QLabel("Files by category")
        title.setObjectName("CardTitle")
        self.chart = DoughnutChart()
        card_layout.addWidget(title)
        card_layout.addWidget(self.chart)
        # Place the chart below the statistics cards.
        page.layout().insertWidget(5, card)

        # Let the taller dashboard scroll on small windows.
        self.pages.removeWidget(page)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(page)
        self.pages.insertWidget(0, scroll)
        self.pages.setCurrentIndex(0)
        page.show()

    def _update_dashboard(self):
        super()._update_dashboard()

        # Keep the last chart when a rescan finds no files.
        if self.last_analysis and self.last_analysis.files:
            self.chart.set_data(self.last_analysis.category_summary())