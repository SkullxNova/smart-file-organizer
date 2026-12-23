
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QStandardPaths
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QStackedWidget, QGridLayout,
    QButtonGroup, QSizePolicy, QFileDialog, QLineEdit,
    QCheckBox, QTableWidget, QTableWidgetItem, QMessageBox,
    QScrollArea, QComboBox,
)

from smart_file_organizer.gui.styles import APP_STYLE
from smart_file_organizer.gui.table_items import SortableItem
from smart_file_organizer.analyzer import FileAnalyzer
from smart_file_organizer.scanner import FileScanner
from smart_file_organizer.categorizer import FileCategorizer
from smart_file_organizer.duplicate_detector import DuplicateDetector
from smart_file_organizer.history import HistoryManager
from smart_file_organizer.organizer import FileOrganizer
from smart_file_organizer.config import ConfigManager


class SmartFileOrganizerWindow(QMainWindow):
    """Main desktop window for Smart File Organizer Pro."""

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Smart File Organizer Pro")
        self.setMinimumSize(900, 600)
        self.resize(1100, 700)
        self.setStyleSheet(APP_STYLE)

        self.last_analysis = None
        self.last_duplicate_groups = []

        self.files_scanned = 0
        self.space_analyzed = 0
        self.duplicates_found = 0
        self.files_organized = 0

        self.pending_operations = []
        self.pending_organization_folder = None

        self.file_scanner = FileScanner()
        self.duplicate_detector = DuplicateDetector()

        project_root = Path(__file__).resolve().parents[3]
        config_path = project_root / "config" / "settings.json"
        self.config_manager = ConfigManager(config_path)

        # One shared categorizer uses the categories saved in settings.
        self.categorizer = FileCategorizer(
            self.config_manager.get_categories()
        )

        app_data = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppDataLocation
        )

        if not app_data:
            app_data = str(Path.home() / ".smart_file_organizer")

        self.history_manager = HistoryManager(
            Path(app_data) / "history.db"
        )

        # Organizer and analyzer use the same categorization rules.
        self.file_organizer = FileOrganizer(
            categorizer=self.categorizer,
            history_manager=self.history_manager
        )

        self._build_ui()

    # ---------------------------------------------------------
    # MAIN WINDOW
    # ---------------------------------------------------------

    def _build_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.pages = QStackedWidget()
        sidebar = self._create_sidebar()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, 1)

        self._create_dashboard()
        self._create_organize_page()
        self._create_duplicates_page()
        self._create_history_page()
        self._create_settings_page()

    def _create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(225)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 25, 16, 20)
        layout.setSpacing(12)

        title = QLabel("SMART FILE")
        title.setObjectName("AppTitle")

        subtitle = QLabel("ORGANIZER PRO")
        subtitle.setObjectName("Subtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(25)

        self.navigation_group = QButtonGroup(self)
        self.navigation_group.setExclusive(True)

        navigation_items = [
            "Dashboard", "Organize Files", "Duplicates",
            "History", "Settings",
        ]

        for index, item in enumerate(navigation_items):
            button = QPushButton(item)
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            self.navigation_group.addButton(button, index)
            layout.addWidget(button)

            button.clicked.connect(
                lambda checked=False, page=index:
                    self.pages.setCurrentIndex(page)
            )

            if index == 0:
                button.setChecked(True)

        layout.addStretch()

        version = QLabel(
            f"Version {self.config_manager.get('application', 'version', '0.1.0')}"
        )
        version.setObjectName("Subtitle")
        layout.addWidget(version)

        return sidebar

    # ---------------------------------------------------------
    # DASHBOARD
    # ---------------------------------------------------------

    def _create_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 26, 30, 26)
        layout.setSpacing(18)

        heading = QLabel("Dashboard")
        heading.setObjectName("PageTitle")

        description = QLabel(
            "A clear overview of your files and recent activity."
        )
        description.setObjectName("Subtitle")

        layout.addWidget(heading)
        layout.addWidget(description)

        hero_card = QFrame()
        hero_card.setObjectName("ContentCard")
        hero_card.setMinimumHeight(132)

        hero_layout = QHBoxLayout(hero_card)
        hero_layout.setContentsMargins(24, 20, 24, 20)
        hero_layout.setSpacing(18)

        hero_text_layout = QVBoxLayout()
        hero_text_layout.setSpacing(7)

        hero_eyebrow = QLabel("YOUR FILE WORKSPACE")
        hero_eyebrow.setObjectName("Subtitle")

        self.welcome_title = QLabel("Ready to organize?")
        self.welcome_title.setObjectName("CardValue")
        self.welcome_title.setWordWrap(True)

        self.welcome_description = QLabel(
            "Scan a folder, review the results, and organize files safely."
        )
        self.welcome_description.setObjectName("Subtitle")
        self.welcome_description.setWordWrap(True)

        hero_text_layout.addWidget(hero_eyebrow)
        hero_text_layout.addWidget(self.welcome_title)
        hero_text_layout.addWidget(self.welcome_description)

        hero_button = QPushButton("Open Organizer")
        hero_button.setObjectName("PrimaryButton")
        hero_button.setCursor(Qt.CursorShape.PointingHandCursor)
        hero_button.setMinimumHeight(42)
        hero_button.clicked.connect(
            lambda: self.pages.setCurrentIndex(1)
        )

        hero_layout.addLayout(hero_text_layout, 1)
        hero_layout.addWidget(hero_button, 0, Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(hero_card)

        stats_heading = QLabel("Workspace Overview")
        stats_heading.setObjectName("CardTitle")
        layout.addWidget(stats_heading)

        cards_layout = QGridLayout()
        cards_layout.setHorizontalSpacing(14)
        cards_layout.setVerticalSpacing(14)

        self.stat_labels = {}
        cards = [
            ("Files Scanned", "files_scanned", "0"),
            ("Space Analyzed", "space_analyzed", "0 B"),
            ("Duplicates Found", "duplicates_found", "0"),
            ("Files Organized", "files_organized", "0"),
        ]

        for index, (title, key, value) in enumerate(cards):
            card, value_label = self._create_stat_card(title, value)
            self.stat_labels[key] = value_label
            cards_layout.addWidget(card, 0, index)

        layout.addLayout(cards_layout)

        actions_heading = QLabel("Quick Actions")
        actions_heading.setObjectName("CardTitle")
        layout.addWidget(actions_heading)

        actions_layout = QGridLayout()
        actions_layout.setHorizontalSpacing(14)
        actions_layout.setVerticalSpacing(12)

        quick_actions = [
            ("Organize Files", "Scan a folder and preview file movements.", "Open", 1, True),
            ("Find Duplicates", "Identify files with identical contents.", "Explore", 2, False),
            ("File History", "Review previous moves and restore files.", "View History", 3, False),
        ]

        for index, (title, detail, button_text, page_index, primary) in enumerate(quick_actions):
            action_card = QFrame()
            action_card.setObjectName("ContentCard")
            action_layout = QVBoxLayout(action_card)
            action_layout.setContentsMargins(16, 14, 16, 14)
            action_layout.setSpacing(8)

            action_title = QLabel(title)
            action_title.setObjectName("CardTitle")

            action_description = QLabel(detail)
            action_description.setObjectName("Subtitle")
            action_description.setWordWrap(True)

            action_button = QPushButton(button_text)
            if primary:
                action_button.setObjectName("PrimaryButton")
            action_button.setCursor(Qt.CursorShape.PointingHandCursor)
            action_button.setMinimumHeight(36)
            action_button.clicked.connect(
                lambda checked=False, target=page_index:
                    self.pages.setCurrentIndex(target)
            )

            action_layout.addWidget(action_title)
            action_layout.addWidget(action_description, 1)
            action_layout.addWidget(action_button)
            actions_layout.addWidget(action_card, 0, index)

        layout.addLayout(actions_layout)
        layout.addStretch()
        self.pages.addWidget(page)


    def _create_organize_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 25, 35, 25)
        layout.setSpacing(12)

        heading = QLabel("Organize Files")
        heading.setObjectName("PageTitle")

        subtitle = QLabel(
            "Scan, preview and safely organize your files."
        )
        subtitle.setObjectName("Subtitle")

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        folder_layout = QHBoxLayout()

        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText(
            "Select a folder to organize..."
        )
        self.folder_input.setReadOnly(True)

        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self._browse_folder)

        folder_layout.addWidget(self.folder_input)
        folder_layout.addWidget(browse_button)
        layout.addLayout(folder_layout)

        controls_layout = QHBoxLayout()

        self.recursive_checkbox = QCheckBox(
            "Include subfolders (scan only; organizing moves top-level files)"
        )

        scan_button = QPushButton("Scan Folder")
        scan_button.setCursor(Qt.CursorShape.PointingHandCursor)
        scan_button.clicked.connect(self._scan_selected_folder)

        controls_layout.addWidget(self.recursive_checkbox)
        controls_layout.addStretch()
        controls_layout.addWidget(scan_button)
        layout.addLayout(controls_layout)

        self.scan_summary = QLabel("No folder scanned yet.")
        self.scan_summary.setObjectName("Subtitle")
        layout.addWidget(self.scan_summary)

        self.file_table = QTableWidget(0, 4)
        self.file_table.setHorizontalHeaderLabels([
            "File Name", "Category", "Size", "Last Modified",
        ])
        self.file_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.file_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.file_table.setAlternatingRowColors(True)
        self.file_table.setSortingEnabled(True)
        self.file_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.file_table, 1)

        preview_controls = QHBoxLayout()

        self.preview_button = QPushButton("Preview Organization")
        self.preview_button.clicked.connect(self._preview_organization)

        self.organize_button = QPushButton("Organize Files")
        self.organize_button.setObjectName("PrimaryButton")
        self.organize_button.setEnabled(False)
        self.organize_button.clicked.connect(
            self._organize_selected_folder
        )

        preview_controls.addWidget(self.preview_button)
        preview_controls.addStretch()
        preview_controls.addWidget(self.organize_button)
        layout.addLayout(preview_controls)

        self.preview_summary = QLabel(
            "Preview your changes before organizing."
        )
        self.preview_summary.setObjectName("Subtitle")
        layout.addWidget(self.preview_summary)

        self.preview_table = QTableWidget(0, 3)
        self.preview_table.setHorizontalHeaderLabels([
            "Current Location", "Category", "New Location",
        ])
        self.preview_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.preview_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.preview_table, 1)

        self.pages.addWidget(page)

    def _invalidate_preview(self):
        self.pending_operations = []
        self.pending_organization_folder = None
        self.preview_table.setRowCount(0)
        self.organize_button.setEnabled(False)
        self.preview_summary.setText(
            "Preview your changes before organizing."
        )

    def _preview_organization(self):
        folder = self.folder_input.text().strip()

        if not folder:
            self.preview_summary.setText(
                "Please select a folder first."
            )
            return

        try:
            operations = self.file_organizer.preview(folder)

            self.pending_operations = operations
            self.pending_organization_folder = str(
                Path(folder).resolve()
            )

            self.preview_table.setSortingEnabled(False)
            self.preview_table.setRowCount(0)

            for operation in operations:
                row = self.preview_table.rowCount()
                self.preview_table.insertRow(row)

                values = [
                    str(operation.source),
                    operation.destination.parent.name,
                    str(operation.destination),
                ]

                for column, value in enumerate(values):
                    self.preview_table.setItem(
                        row, column, QTableWidgetItem(value)
                    )

            self.preview_table.setSortingEnabled(True)
            self.preview_table.resizeColumnsToContents()

            if operations:
                self.preview_summary.setText(
                    f"Preview ready: {len(operations)} files "
                    "will be moved. Review the destinations below."
                )
                self.organize_button.setEnabled(True)
            else:
                self.preview_summary.setText(
                    "No files need organizing in this folder."
                )
                self.organize_button.setEnabled(False)

        except (OSError, ValueError) as error:
            self._invalidate_preview()
            self.preview_summary.setText(f"Preview failed: {error}")

    def _organize_selected_folder(self):
        folder = self.folder_input.text().strip()

        if not folder:
            return

        if not self.pending_operations:
            QMessageBox.information(
                self, "No Preview",
                "Please preview the organization first."
            )
            return

        try:
            current_folder = str(Path(folder).resolve())
        except OSError as error:
            QMessageBox.warning(self, "Invalid Folder", str(error))
            return

        if current_folder != self.pending_organization_folder:
            self._invalidate_preview()
            QMessageBox.warning(
                self, "Preview Expired",
                "The selected folder has changed. "
                "Please create a new preview."
            )
            return

        try:
            current_operations = self.file_organizer.preview(folder)

            old_plan = {
                (str(op.source), str(op.destination))
                for op in self.pending_operations
            }
            new_plan = {
                (str(op.source), str(op.destination))
                for op in current_operations
            }

            if old_plan != new_plan:
                self._invalidate_preview()
                QMessageBox.warning(
                    self, "Preview Expired",
                    "The folder contents have changed since the preview. "
                    "Please create a new preview before organizing."
                )
                return

        except (OSError, ValueError) as error:
            self._invalidate_preview()
            QMessageBox.warning(self, "Preview Failed", str(error))
            return

        file_count = len(self.pending_operations)

        confirmation = QMessageBox.question(
            self,
            "Confirm File Organization",
            f"Are you sure you want to organize {file_count} files?\n\n"
            "Files will be moved into category folders "
            "inside the selected directory.\n\n"
            "Successful movements will be saved in History.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        self.organize_button.setEnabled(False)

        try:
            result = self.file_organizer.organize(
                folder, confirm=True
            )

            moved_count = len(result.moved_files)
            self.files_organized += moved_count

            self._update_dashboard()
            self._invalidate_preview()
            self._refresh_history()

            summary = f"Successfully organized {moved_count} files."

            if result.errors:
                summary += (
                    f"\n\n{len(result.errors)} operation(s) "
                    "could not be completed:\n"
                    + "\n".join(result.errors[:5])
                )

            self.preview_summary.setText(summary)

            if result.errors:
                QMessageBox.warning(
                    self, "Organization Completed with Errors", summary
                )
            else:
                QMessageBox.information(
                    self, "Organization Successful", summary
                )

            # Refresh the table without replacing the scan statistics.
            self._scan_selected_folder(update_dashboard=False)

            self.welcome_title.setText(f"Organized {moved_count} files.")
            self.welcome_description.setText(
                "You can review or undo these moves in History."
            )

        except (OSError, ValueError, PermissionError) as error:
            QMessageBox.critical(
                self, "Organization Failed", str(error)
            )
            self._invalidate_preview()

    # ---------------------------------------------------------
    # DUPLICATE FINDER
    # ---------------------------------------------------------

    def _create_duplicates_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(18)

        heading = QLabel("Duplicate Finder")
        heading.setObjectName("PageTitle")

        subtitle = QLabel(
            "Find files with identical contents using SHA-256."
        )
        subtitle.setObjectName("Subtitle")

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        folder_layout = QHBoxLayout()

        folder_label = QLabel(
            "Using the folder selected in Organize Files."
        )
        folder_label.setObjectName("Subtitle")

        browse_button = QPushButton("Browse Folder")
        browse_button.clicked.connect(self._browse_folder)

        folder_layout.addWidget(folder_label)
        folder_layout.addStretch()
        folder_layout.addWidget(browse_button)
        layout.addLayout(folder_layout)

        controls_layout = QHBoxLayout()

        self.duplicate_recursive_checkbox = QCheckBox(
            "Include subfolders"
        )

        self.find_duplicates_button = QPushButton("Find Duplicates")
        self.find_duplicates_button.setObjectName("PrimaryButton")
        self.find_duplicates_button.clicked.connect(
            self._find_duplicates
        )

        controls_layout.addWidget(self.duplicate_recursive_checkbox)
        controls_layout.addStretch()
        controls_layout.addWidget(self.find_duplicates_button)
        layout.addLayout(controls_layout)

        self.duplicate_summary = QLabel(
            "Select a folder and click Find Duplicates."
        )
        self.duplicate_summary.setObjectName("Subtitle")
        layout.addWidget(self.duplicate_summary)

        self.duplicate_table = QTableWidget(0, 3)
        self.duplicate_table.setHorizontalHeaderLabels([
            "Group", "File Path", "Wasted Space",
        ])
        self.duplicate_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.duplicate_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.duplicate_table.setAlternatingRowColors(True)
        self.duplicate_table.setSortingEnabled(True)
        self.duplicate_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.duplicate_table, 1)

        self.pages.addWidget(page)

    def _find_duplicates(self):
        if not self.config_manager.get(
            "organization", "detect_duplicates", True
        ):
            QMessageBox.information(
                self, "Duplicate Detection Disabled",
                "Enable duplicate detection in Settings to use this feature."
            )
            return

        folder = self.folder_input.text().strip()

        if not folder:
            self.duplicate_summary.setText(
                "Please select a folder first."
            )
            return

        try:
            scan_result = self.file_scanner.scan_directory(
                folder,
                recursive=self.duplicate_recursive_checkbox.isChecked()
            )

            file_paths = [
                file_info.path for file_info in scan_result.files
            ]

            duplicate_groups = (
                self.duplicate_detector.find_duplicates(file_paths)
            )

            self.last_duplicate_groups = duplicate_groups

            self.duplicates_found = sum(
                len(group.files) - 1 for group in duplicate_groups
            )

            self.stat_labels["duplicates_found"].setText(
                str(self.duplicates_found)
            )

            self.duplicate_table.setSortingEnabled(False)
            self.duplicate_table.setRowCount(0)

            for group_number, group in enumerate(
                duplicate_groups, start=1
            ):
                for file_index, file_path in enumerate(group.files):
                    row = self.duplicate_table.rowCount()
                    self.duplicate_table.insertRow(row)

                    values = [
                        f"Group {group_number}",
                        str(file_path),
                        (
                            self._format_file_size(group.wasted_space_bytes)
                            if file_index == 0 else ""
                        ),
                    ]

                    order = (group_number, file_index)
                    items = [
                        SortableItem(values[0], order),
                        QTableWidgetItem(values[1]),
                        SortableItem(
                            values[2],
                            (group.wasted_space_bytes, *order)
                        ),
                    ]

                    for column, item in enumerate(items):
                        self.duplicate_table.setItem(row, column, item)

            self.duplicate_table.setSortingEnabled(True)
            self.duplicate_table.resizeColumnsToContents()

            total_wasted_space = sum(
                group.wasted_space_bytes for group in duplicate_groups
            )

            self.duplicate_summary.setText(
                f"Found {len(duplicate_groups)} duplicate groups | "
                f"{self.duplicates_found} redundant copies | "
                f"Wasted space: "
                f"{self._format_file_size(total_wasted_space)} | "
                f"Scanning errors: {len(scan_result.errors)} | "
                f"Unreadable files skipped: "
                f"{len(self.duplicate_detector.errors)}"
            )

        except (OSError, ValueError) as error:
            self.duplicate_summary.setText(
                f"Duplicate scan failed: {error}"
            )

    # ---------------------------------------------------------
    # HISTORY
    # ---------------------------------------------------------

    def _create_history_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(18)

        heading = QLabel("File History")
        heading.setObjectName("PageTitle")

        subtitle = QLabel(
            "View previous file movements and restore files "
            "to their original locations."
        )
        subtitle.setObjectName("Subtitle")

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        controls_layout = QHBoxLayout()

        self.history_count_label = QLabel("Loading history...")
        self.history_count_label.setObjectName("Subtitle")

        refresh_button = QPushButton("Refresh History")
        refresh_button.clicked.connect(self._refresh_history)

        self.undo_button = QPushButton("Undo Selected")
        self.undo_button.setObjectName("PrimaryButton")
        self.undo_button.clicked.connect(self._undo_selected_move)

        self.undo_all_button = QPushButton("Undo All")
        self.undo_all_button.clicked.connect(self._undo_all_moves)

        controls_layout.addWidget(self.history_count_label)
        controls_layout.addStretch()
        controls_layout.addWidget(refresh_button)
        controls_layout.addWidget(self.undo_button)
        controls_layout.addWidget(self.undo_all_button)
        layout.addLayout(controls_layout)

        self.history_table = QTableWidget(0, 5)
        self.history_table.setHorizontalHeaderLabels([
            "ID", "Original Location", "New Location",
            "Moved At", "Status",
        ])
        self.history_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.history_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.history_table.setSelectionMode(
            QTableWidget.SelectionMode.ExtendedSelection
        )
        self.history_table.setAlternatingRowColors(True)
        self.history_table.setSortingEnabled(True)
        self.history_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.history_table, 1)

        self.history_status = QLabel(
            "Your file movement history will appear here."
        )
        self.history_status.setObjectName("Subtitle")
        layout.addWidget(self.history_status)

        self.pages.addWidget(page)
        self._refresh_history()

    def _refresh_history(self):
        try:
            history_entries = self.history_manager.get_history()

            self.history_table.setSortingEnabled(False)
            self.history_table.setRowCount(0)

            for entry in history_entries:
                row = self.history_table.rowCount()
                self.history_table.insertRow(row)

                status = "Undone" if entry.undone else "Completed"

                try:
                    moved_at = datetime.fromisoformat(
                        entry.moved_at
                    ).strftime("%d-%m-%Y %H:%M:%S")
                except ValueError:
                    moved_at = entry.moved_at

                values = [
                    str(entry.id), entry.source, entry.destination,
                    moved_at, status,
                ]

                for column, value in enumerate(values):
                    if column == 0:
                        item = SortableItem(value, entry.id)
                    elif column == 3:
                        item = SortableItem(value, entry.moved_at)
                    else:
                        item = QTableWidgetItem(str(value))

                    if column == 0:
                        item.setData(Qt.ItemDataRole.UserRole, entry.id)

                    self.history_table.setItem(row, column, item)

            self.history_table.setSortingEnabled(True)
            self.history_table.resizeColumnsToContents()

            completed_count = sum(
                1 for entry in history_entries if not entry.undone
            )

            self.history_count_label.setText(
                f"{len(history_entries)} recorded movements | "
                f"{completed_count} available to undo"
            )

            self.undo_all_button.setEnabled(completed_count > 0)
            self.undo_button.setEnabled(completed_count > 0)

            if history_entries:
                self.history_status.setText(
                    "Select one or more completed movements to restore them."
                )
            else:
                self.history_status.setText(
                    "No movement records yet. "
                    "History will appear here after files are organized."
                )

        except Exception as error:
            self.history_status.setText(
                f"Could not load history: {error}"
            )
            self.undo_all_button.setEnabled(False)
            self.undo_button.setEnabled(False)

    def _get_selected_history_ids(self):
        selected_rows = {
            index.row()
            for index in self.history_table.selectionModel().selectedRows()
        }

        history_ids = []

        for row in selected_rows:
            id_item = self.history_table.item(row, 0)

            if id_item is None:
                continue

            history_id = id_item.data(Qt.ItemDataRole.UserRole)

            if history_id is not None:
                history_ids.append(history_id)

        return history_ids

    def _undo_selected_move(self):
        history_ids = self._get_selected_history_ids()

        if not history_ids:
            QMessageBox.information(
                self, "No Selection",
                "Please select one or more history entries first.\n\n"
                "Tip: Hold Ctrl to select individual files, "
                "or Shift to select a range."
            )
            return

        try:
            history_entries = self.history_manager.get_history()
            entries_by_id = {
                entry.id: entry for entry in history_entries
            }

            eligible_ids = [
                history_id for history_id in history_ids
                if history_id in entries_by_id
                and not entries_by_id[history_id].undone
            ]

        except Exception as error:
            QMessageBox.warning(self, "History Error", str(error))
            return

        if not eligible_ids:
            QMessageBox.information(
                self, "Nothing to Undo",
                "The selected movements have already been undone."
            )
            return

        self._undo_history_ids(
            eligible_ids, "Undo Selected Movements"
        )

    def _undo_all_moves(self):
        try:
            history_entries = self.history_manager.get_history()
            eligible_ids = [
                entry.id for entry in history_entries if not entry.undone
            ]

        except Exception as error:
            QMessageBox.warning(self, "History Error", str(error))
            return

        if not eligible_ids:
            QMessageBox.information(
                self, "Nothing to Undo",
                "There are no completed movements to restore."
            )
            return

        self._undo_history_ids(eligible_ids, "Undo All Movements")

    def _undo_history_ids(self, history_ids, dialog_title):
        count = len(history_ids)

        confirmation = QMessageBox.question(
            self,
            dialog_title,
            f"Are you sure you want to restore {count} file(s)?\n\n"
            "Files will be moved back to their original locations.\n"
            "Existing files will never be overwritten.\n\n"
            "If a file cannot be restored, the other files "
            "will still be processed.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        successful = 0
        failed = []

        for history_id in history_ids:
            try:
                self.history_manager.undo_move(history_id)
                successful += 1
            except Exception as error:
                failed.append(f"History ID {history_id}: {error}")

        self._refresh_history()

        summary = (
            f"Restored successfully: {successful}\n"
            f"Could not restore: {len(failed)}"
        )

        if failed:
            summary += "\n\nProblems:\n" + "\n".join(failed[:8])

            if len(failed) > 8:
                summary += (
                    f"\n...and {len(failed) - 8} more error(s)."
                )

            QMessageBox.warning(
                self, "Undo Completed with Errors", summary
            )
        else:
            QMessageBox.information(self, "Undo Successful", summary)

        self.history_status.setText(summary)

    # ---------------------------------------------------------
    # SETTINGS PAGE
    # ---------------------------------------------------------

    def _create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(16)

        heading = QLabel("Settings")
        heading.setObjectName("PageTitle")

        subtitle = QLabel(
            "Manage your application preferences and organization rules."
        )
        subtitle.setObjectName("Subtitle")

        layout.addWidget(heading)
        layout.addWidget(subtitle)

        # Appearance
        appearance_card = QFrame()
        appearance_card.setObjectName("ContentCard")

        appearance_layout = QVBoxLayout(appearance_card)
        appearance_layout.setContentsMargins(20, 18, 20, 18)
        appearance_layout.setSpacing(10)

        appearance_title = QLabel("Appearance")
        appearance_title.setObjectName("CardValue")

        appearance_description = QLabel(
            "Current interface theme: Obsidian Black + Electric Blue"
        )
        appearance_description.setObjectName("Subtitle")
        appearance_description.setWordWrap(True)

        appearance_layout.addWidget(appearance_title)
        appearance_layout.addWidget(appearance_description)
        layout.addWidget(appearance_card)

        # Organization preferences
        organization_card = QFrame()
        organization_card.setObjectName("ContentCard")

        organization_layout = QVBoxLayout(organization_card)
        organization_layout.setContentsMargins(20, 18, 20, 18)
        organization_layout.setSpacing(10)

        organization_title = QLabel("Organization Preferences")
        organization_title.setObjectName("CardValue")

        organization_description = QLabel(
            "Choose which optional features are enabled."
        )
        organization_description.setObjectName("Subtitle")
        organization_description.setWordWrap(True)

        self.detect_duplicates_setting = QCheckBox(
            "Enable duplicate detection"
        )
        self.detect_duplicates_setting.setMinimumHeight(32)
        self.detect_duplicates_setting.setChecked(
            self.config_manager.get(
                "organization", "detect_duplicates", True
            )
        )
        self.detect_duplicates_setting.stateChanged.connect(
            self._save_duplicate_detection_setting
        )

        organization_layout.addWidget(organization_title)
        organization_layout.addWidget(organization_description)
        organization_layout.addWidget(self.detect_duplicates_setting)
        layout.addWidget(organization_card)

        # Safety protections
        safety_card = QFrame()
        safety_card.setObjectName("ContentCard")

        safety_layout = QVBoxLayout(safety_card)
        safety_layout.setContentsMargins(20, 18, 20, 18)
        safety_layout.setSpacing(10)

        safety_title = QLabel("Safety Protections")
        safety_title.setObjectName("CardValue")

        safety_description = QLabel(
            "These protections are always enabled to prevent "
            "accidental file changes."
        )
        safety_description.setObjectName("Subtitle")
        safety_description.setWordWrap(True)

        self.preview_safety_setting = QCheckBox(
            "Require preview before moving files"
        )
        self.preview_safety_setting.setChecked(True)
        self.preview_safety_setting.setEnabled(False)
        self.preview_safety_setting.setMinimumHeight(32)

        self.overwrite_safety_setting = QCheckBox(
            "Prevent overwriting existing files"
        )
        self.overwrite_safety_setting.setChecked(True)
        self.overwrite_safety_setting.setEnabled(False)
        self.overwrite_safety_setting.setMinimumHeight(32)

        safety_layout.addWidget(safety_title)
        safety_layout.addWidget(safety_description)
        safety_layout.addWidget(self.preview_safety_setting)
        safety_layout.addWidget(self.overwrite_safety_setting)
        layout.addWidget(safety_card)

        # File categories and custom rules
        categories_card = QFrame()
        categories_card.setObjectName("ContentCard")

        categories_layout = QVBoxLayout(categories_card)
        categories_layout.setContentsMargins(20, 18, 20, 18)
        categories_layout.setSpacing(10)

        categories_title = QLabel("Custom Organization Rules")
        categories_title.setObjectName("CardValue")

        categories_description = QLabel(
            "Create categories and manage which file extensions "
            "belong to each category. Changes are saved automatically."
        )
        categories_description.setObjectName("Subtitle")
        categories_description.setWordWrap(True)

        self.categories_table = QTableWidget(0, 2)
        self.categories_table.setHorizontalHeaderLabels([
            "Category", "Extensions",
        ])
        self.categories_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.categories_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.categories_table.setAlternatingRowColors(True)
        self.categories_table.horizontalHeader().setStretchLastSection(
            True
        )
        self.categories_table.setMinimumHeight(170)

        categories_layout.addWidget(categories_title)
        categories_layout.addWidget(categories_description)
        categories_layout.addWidget(self.categories_table)

        # Add category controls
        add_category_label = QLabel("Add a new category")
        add_category_label.setObjectName("CardTitle")

        add_category_layout = QHBoxLayout()

        self.new_category_input = QLineEdit()
        self.new_category_input.setPlaceholderText(
            "Category name (e.g. Programming)"
        )

        add_category_button = QPushButton("Add Category")
        add_category_button.clicked.connect(self._add_category)

        add_category_layout.addWidget(self.new_category_input, 1)
        add_category_layout.addWidget(add_category_button)

        categories_layout.addWidget(add_category_label)
        categories_layout.addLayout(add_category_layout)

        # Add and remove extensions
        extension_label = QLabel("Manage category extensions")
        extension_label.setObjectName("CardTitle")

        self.category_selector = QComboBox()
        self.category_selector.setMinimumWidth(150)

        self.extension_input = QLineEdit()
        self.extension_input.setPlaceholderText(
            "Extension (e.g. .py)"
        )

        extension_layout = QHBoxLayout()
        extension_layout.addWidget(self.category_selector, 1)
        extension_layout.addWidget(self.extension_input, 1)

        categories_layout.addWidget(extension_label)
        categories_layout.addLayout(extension_layout)

        extension_buttons_layout = QHBoxLayout()

        add_extension_button = QPushButton("Add Extension")
        add_extension_button.clicked.connect(self._add_extension)

        remove_extension_button = QPushButton("Remove Extension")
        remove_extension_button.clicked.connect(self._remove_extension)

        extension_buttons_layout.addWidget(add_extension_button)
        extension_buttons_layout.addWidget(remove_extension_button)

        categories_layout.addLayout(extension_buttons_layout)

        # Remove category
        remove_category_layout = QHBoxLayout()

        remove_category_description = QLabel(
            "Remove the currently selected category and its rules."
        )
        remove_category_description.setObjectName("Subtitle")
        remove_category_description.setWordWrap(True)

        remove_category_button = QPushButton("Remove Category")
        remove_category_button.clicked.connect(self._remove_category)

        remove_category_layout.addWidget(
            remove_category_description, 1
        )
        remove_category_layout.addWidget(remove_category_button)

        categories_layout.addLayout(remove_category_layout)

        layout.addWidget(categories_card)

        # About
        about_card = QFrame()
        about_card.setObjectName("ContentCard")

        about_layout = QVBoxLayout(about_card)
        about_layout.setContentsMargins(20, 18, 20, 18)
        about_layout.setSpacing(10)

        about_title = QLabel("About")
        about_title.setObjectName("CardValue")

        app_name = self.config_manager.get(
            "application", "name", "Smart File Organizer Pro"
        )
        app_version = self.config_manager.get(
            "application", "version", "0.1.0"
        )

        about_description = QLabel(
            f"{app_name} | Version {app_version}"
        )
        about_description.setObjectName("Subtitle")
        about_description.setWordWrap(True)

        about_layout.addWidget(about_title)
        about_layout.addWidget(about_description)
        layout.addWidget(about_card)

        # Reset
        reset_card = QFrame()
        reset_card.setObjectName("ContentCard")

        reset_layout = QHBoxLayout(reset_card)
        reset_layout.setContentsMargins(20, 16, 20, 16)
        reset_layout.setSpacing(12)

        reset_description = QLabel(
            "Restore configurable preferences to their defaults."
        )
        reset_description.setObjectName("Subtitle")
        reset_description.setWordWrap(True)

        reset_button = QPushButton("Reset Settings")
        reset_button.setMinimumHeight(38)
        reset_button.clicked.connect(self._reset_settings)

        reset_layout.addWidget(reset_description, 1)
        reset_layout.addWidget(reset_button)
        layout.addWidget(reset_card)

        layout.addStretch()

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        scroll_area.setWidget(page)

        self.pages.addWidget(scroll_area)

        self._refresh_categories_table()

    def _save_duplicate_detection_setting(self, state):
        enabled = state == Qt.CheckState.Checked.value

        try:
            self.config_manager.set(
                "organization", "detect_duplicates", enabled
            )
            self.config_manager.save()

            self.find_duplicates_button.setEnabled(enabled)

            if enabled:
                self.duplicate_summary.setText(
                    "Duplicate detection is enabled. "
                    "Select a folder and click Find Duplicates."
                )
            else:
                self.duplicate_summary.setText(
                    "Duplicate detection is disabled in Settings."
                )
                self.duplicate_table.setRowCount(0)
                self.last_duplicate_groups = []
                self.duplicates_found = 0
                self._update_dashboard()

        except OSError as error:
            QMessageBox.warning(
                self, "Settings Save Failed",
                f"Could not save your preference:\n{error}"
            )

    def _refresh_categories_table(self):
        categories = self.config_manager.get_categories()

        self.categories_table.setRowCount(0)

        if not isinstance(categories, dict):
            return

        self.category_selector.blockSignals(True)
        self.category_selector.clear()

        for category, extensions in categories.items():
            row = self.categories_table.rowCount()
            self.categories_table.insertRow(row)

            extension_text = ", ".join(
                str(extension) for extension in extensions
            )

            self.categories_table.setItem(
                row, 0, QTableWidgetItem(str(category))
            )
            self.categories_table.setItem(
                row, 1, QTableWidgetItem(extension_text)
            )

            self.category_selector.addItem(str(category))

        self.category_selector.blockSignals(False)
        self.categories_table.resizeColumnsToContents()

    def _refresh_categorizer_after_rule_change(self):
        """Apply saved rules to the shared analyzer and organizer."""
        self.categorizer.set_categories(
            self.config_manager.get_categories()
        )

        # Existing previews may now point to outdated destinations.
        self._invalidate_preview()

        self._refresh_categories_table()

    def _add_category(self):
        category = self.new_category_input.text().strip()

        if not category:
            QMessageBox.warning(
                self, "Missing Category",
                "Please enter a category name."
            )
            return

        try:
            self.config_manager.add_category(category)
            self._refresh_categorizer_after_rule_change()

            self.new_category_input.clear()

            QMessageBox.information(
                self, "Category Added",
                f"The category '{category}' was added successfully."
            )

        except (ValueError, OSError) as error:
            QMessageBox.warning(
                self, "Could Not Add Category", str(error)
            )

    def _add_extension(self):
        category = self.category_selector.currentText()
        extension = self.extension_input.text().strip()

        if not category:
            QMessageBox.warning(
                self, "No Category Selected",
                "Please create or select a category first."
            )
            return

        if not extension:
            QMessageBox.warning(
                self, "Missing Extension",
                "Please enter a file extension, such as .py."
            )
            return

        try:
            self.config_manager.add_extension(category, extension)
            self._refresh_categorizer_after_rule_change()

            self.extension_input.clear()

            QMessageBox.information(
                self, "Extension Added",
                f"'{extension}' was added to '{category}'."
            )

        except (ValueError, OSError) as error:
            QMessageBox.warning(
                self, "Could Not Add Extension", str(error)
            )

    def _remove_extension(self):
        category = self.category_selector.currentText()
        extension = self.extension_input.text().strip()

        if not category:
            QMessageBox.warning(
                self, "No Category Selected",
                "Please select a category first."
            )
            return

        if not extension:
            QMessageBox.warning(
                self, "Missing Extension",
                "Enter the extension you want to remove."
            )
            return

        confirmation = QMessageBox.question(
            self,
            "Remove Extension",
            f"Remove '{extension}' from '{category}'?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            self.config_manager.remove_extension(category, extension)
            self._refresh_categorizer_after_rule_change()

            self.extension_input.clear()

            QMessageBox.information(
                self, "Extension Removed",
                f"'{extension}' was removed from '{category}'."
            )

        except (ValueError, OSError) as error:
            QMessageBox.warning(
                self, "Could Not Remove Extension", str(error)
            )

    def _remove_category(self):
        category = self.category_selector.currentText()

        if not category:
            QMessageBox.warning(
                self, "No Category Selected",
                "Please select a category first."
            )
            return

        confirmation = QMessageBox.question(
            self,
            "Remove Category",
            f"Are you sure you want to remove '{category}'?\n\n"
            "Its extension rules will also be removed. "
            "This does not move or delete any existing files.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            self.config_manager.remove_category(category)
            self._refresh_categorizer_after_rule_change()

            QMessageBox.information(
                self, "Category Removed",
                f"The category '{category}' was removed."
            )

        except (ValueError, OSError) as error:
            QMessageBox.warning(
                self, "Could Not Remove Category", str(error)
            )

    def _reset_settings(self):
        confirmation = QMessageBox.question(
            self,
            "Reset Settings",
            "Are you sure you want to restore the default settings?\n\n"
            "Your file movement history will not be deleted.",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            self.config_manager.reset()

            # Refresh the shared categorizer after resetting configuration.
            self.categorizer.set_categories(
                self.config_manager.get_categories()
            )

            # Any old preview may now use outdated category destinations.
            self._invalidate_preview()

            enabled = self.config_manager.get(
                "organization", "detect_duplicates", True
            )

            self.detect_duplicates_setting.blockSignals(True)
            self.detect_duplicates_setting.setChecked(enabled)
            self.detect_duplicates_setting.blockSignals(False)

            self.find_duplicates_button.setEnabled(enabled)
            self._refresh_categories_table()

            QMessageBox.information(
                self, "Settings Reset",
                "Default settings have been restored successfully."
            )

        except (OSError, ValueError) as error:
            QMessageBox.critical(
                self, "Reset Failed",
                f"Could not reset settings:\n{error}"
            )

    # ---------------------------------------------------------
    # SHARED HELPERS
    # ---------------------------------------------------------

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self, "Select Folder to Scan"
        )

        if folder:
            self.folder_input.setText(folder)

            self.scan_summary.setText(
                "Folder selected. Click Scan Folder to begin."
            )
            self.duplicate_summary.setText(
                "Folder selected. Click Find Duplicates to begin."
            )

            self._invalidate_preview()

    def _scan_selected_folder(self, *_, update_dashboard=True):
        folder = self.folder_input.text().strip()

        if not folder:
            self.scan_summary.setText(
                "Please select a folder first."
            )
            return

        try:
            analyzer = FileAnalyzer(
                scanner=self.file_scanner,
                categorizer=self.categorizer
            )

            result = analyzer.analyze(
                folder,
                recursive=self.recursive_checkbox.isChecked()
            )

            if update_dashboard:
                self.last_analysis = result
                self.files_scanned = result.total_files
                self.space_analyzed = result.total_size_bytes

                self._update_dashboard()
                self._update_welcome()

            self.file_table.setSortingEnabled(False)
            self.file_table.setRowCount(0)

            for item in result.files:
                row = self.file_table.rowCount()
                self.file_table.insertRow(row)

                file_info = item.file

                values = [
                    file_info.name,
                    item.category,
                    self._format_file_size(file_info.size_bytes),
                    file_info.modified_at.strftime("%d-%m-%Y %H:%M"),
                ]

                for column, value in enumerate(values):
                    if column == 2:
                        table_item = SortableItem(value, file_info.size_bytes)
                    elif column == 3:
                        table_item = SortableItem(value, file_info.modified_at)
                    else:
                        table_item = QTableWidgetItem(str(value))

                    if column == 2:
                        table_item.setTextAlignment(
                            Qt.AlignmentFlag.AlignRight
                            | Qt.AlignmentFlag.AlignVCenter
                        )

                    self.file_table.setItem(row, column, table_item)

            self.file_table.setSortingEnabled(True)
            self.file_table.resizeColumnsToContents()

            self.scan_summary.setText(
                f"Found {result.total_files} files | "
                f"Total size: "
                f"{self._format_file_size(result.total_size_bytes)} | "
                f"Scanning errors: {len(result.errors)}"
            )

        except (OSError, ValueError) as error:
            self.scan_summary.setText(f"Scanning failed: {error}")

    def _update_dashboard(self):
        self.stat_labels["files_scanned"].setText(
            str(self.files_scanned)
        )
        self.stat_labels["space_analyzed"].setText(
            self._format_file_size(self.space_analyzed)
        )
        self.stat_labels["duplicates_found"].setText(
            str(self.duplicates_found)
        )
        self.stat_labels["files_organized"].setText(
            str(self.files_organized)
        )

    def _update_welcome(self):
        """Describe the latest scan on the dashboard."""

        if self.files_scanned > 0:
            self.welcome_title.setText(
                "Your files have been analyzed!"
            )
            self.welcome_description.setText(
                f"Successfully analyzed {self.files_scanned} files."
            )
        else:
            self.welcome_title.setText("No files found.")
            self.welcome_description.setText(
                "Try selecting another folder to scan."
            )

    @staticmethod
    def _format_file_size(size_bytes):
        size = float(size_bytes)

        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024 or unit == "TB":
                return f"{size:.2f} {unit}"
            size /= 1024

    def _create_stat_card(self, title, value):
        card = QFrame()
        card.setObjectName("ContentCard")
        card.setMinimumHeight(112)
        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        layout = QVBoxLayout(card)
        layout.setContentsMargins(17, 14, 17, 14)
        layout.setSpacing(9)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        title_label.setWordWrap(True)

        value_label = QLabel(value)
        value_label.setObjectName("CardValue")
        value_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addStretch()

        return card, value_label


