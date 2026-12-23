import sys

from PySide6.QtWidgets import QApplication

from smart_file_organizer.gui.premium_window import PremiumWindow


def main():
    """Start Smart File Organizer Pro."""

    app = QApplication(sys.argv)

    app.setApplicationName("Smart File Organizer Pro")
    app.setOrganizationName("SkullxNova")

    window = PremiumWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()