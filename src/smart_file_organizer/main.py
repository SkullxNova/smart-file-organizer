
import sys

from PySide6.QtWidgets import QApplication

from smart_file_organizer.gui.main_window import (
    SmartFileOrganizerWindow
)


def main():
    """Start Smart File Organizer Pro."""

    app = QApplication(sys.argv)

    app.setApplicationName("Smart File Organizer Pro")
    app.setOrganizationName("SkullxNova")

    window = SmartFileOrganizerWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
