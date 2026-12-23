import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication, QMessageBox

from smart_file_organizer.categorizer import FileCategorizer
from smart_file_organizer.config import ConfigManager
from smart_file_organizer.duplicate_detector import DuplicateDetector
from smart_file_organizer.gui import main_window


def write_old_config(path, categories):
    path.write_text(json.dumps({"categories": categories}), encoding="utf-8")


def test_old_rules_gain_new_defaults_and_keep_custom_ones(tmp_path):
    path = tmp_path / "settings.json"
    write_old_config(path, {"Documents": [".pdf"], "Code": [".py", ".csv"]})

    categories = ConfigManager(path).get_categories()

    assert ".pptx" in categories["Documents"]
    assert ".csv" in categories["Code"]
    assert ".csv" not in categories["Documents"]
    assert categories["Applications"] == [".exe", ".msi"]
    assert "Images" not in categories
    assert (tmp_path / "settings.json.bak").exists()


def test_rules_upgrade_happens_only_once(tmp_path):
    path = tmp_path / "settings.json"
    write_old_config(path, {"Documents": [".pdf"]})
    ConfigManager(path).remove_extension("Documents", ".pptx")

    assert ".pptx" not in ConfigManager(path).get_categories()["Documents"]


def test_invalid_settings_are_backed_up(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("{broken", encoding="utf-8")

    ConfigManager(path)

    backup = tmp_path / "settings.json.invalid.bak"
    assert backup.read_text(encoding="utf-8") == "{broken"


@pytest.mark.parametrize("name", ["CON", "nul", "Com1", "LPT9"])
def test_windows_reserved_names_are_rejected(name):
    with pytest.raises(ValueError):
        FileCategorizer.validate_category_name(name)


def test_existing_reserved_category_is_renamed_not_lost(tmp_path):
    path = tmp_path / "settings.json"
    write_old_config(path, {"CON": [".abc"]})

    assert ".abc" in ConfigManager(path).get_categories()["CON files"]


def test_unreadable_file_does_not_stop_duplicate_search(tmp_path, monkeypatch):
    paths = [tmp_path / name for name in ("a", "b", "locked")]
    for path in paths:
        path.write_bytes(b"same")

    original = DuplicateDetector.calculate_hash

    def fake_hash(self, file_path):
        if file_path.name == "locked":
            raise PermissionError("in use")
        return original(self, file_path)

    monkeypatch.setattr(DuplicateDetector, "calculate_hash", fake_hash)
    detector = DuplicateDetector()
    groups = detector.find_duplicates(paths)

    assert len(groups[0].files) == 2
    assert len(detector.errors) == 1


@pytest.fixture
def window(tmp_path, monkeypatch):
    """A window that never touches real settings or history."""

    app = QApplication.instance() or QApplication([])
    settings = tmp_path / "app" / "settings.json"

    class FakePaths:
        StandardLocation = main_window.QStandardPaths.StandardLocation

        @staticmethod
        def writableLocation(_):
            return str(tmp_path / "app")

    monkeypatch.setattr(main_window, "QStandardPaths", FakePaths)
    monkeypatch.setattr(
        main_window, "ConfigManager", lambda _: ConfigManager(settings)
    )
    monkeypatch.setattr(
        QMessageBox, "question",
        lambda *a: QMessageBox.StandardButton.Yes
    )
    monkeypatch.setattr(QMessageBox, "information", lambda *a: None)

    widget = main_window.SmartFileOrganizerWindow()
    yield widget
    widget.close()
    app.processEvents()


def test_dashboard_keeps_scan_totals_after_organizing(window, tmp_path):
    folder = tmp_path / "files"
    folder.mkdir()
    (folder / "a.txt").write_text("a")

    window.folder_input.setText(str(folder))
    window._scan_selected_folder()
    window._preview_organization()
    window._organize_selected_folder()

    assert window.files_scanned == 1
    assert window.welcome_title.text() == "Organized 1 files."


def test_file_sizes_sort_numerically(window, tmp_path):
    folder = tmp_path / "files"
    folder.mkdir()
    for name, size in [("big", 2_000_000), ("small", 100), ("mid", 5000)]:
        (folder / name).write_bytes(b"x" * size)

    window.folder_input.setText(str(folder))
    window._scan_selected_folder()
    window.file_table.sortItems(2)

    names = [window.file_table.item(row, 0).text() for row in range(3)]
    assert names == ["small", "mid", "big"]
