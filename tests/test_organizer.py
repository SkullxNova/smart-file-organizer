
import pytest

import smart_file_organizer.organizer as organizer_module

from smart_file_organizer.organizer import FileOrganizer
from smart_file_organizer.history import HistoryManager


def test_preview_does_not_move_files(tmp_path):
    file = tmp_path / "photo.jpg"
    file.write_text("image")

    organizer = FileOrganizer()
    operations = organizer.preview(tmp_path)

    assert len(operations) == 1
    assert operations[0].source == file
    assert operations[0].destination.parent.name == "Images"
    assert file.exists()


def test_ignores_symbolic_links(tmp_path):
    source_dir = tmp_path / "source"
    target_dir = tmp_path / "target"

    source_dir.mkdir()
    target_dir.mkdir()

    target_file = target_dir / "original.txt"
    target_file.write_text("original content")

    link = source_dir / "linked.txt"

    try:
        link.symlink_to(target_file)
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links are not supported.")

    organizer = FileOrganizer()
    operations = organizer.preview(source_dir)

    assert len(operations) == 0
    assert link.is_symlink()
    assert target_file.exists()
    assert target_file.read_text() == "original content"


def test_excludes_configured_files(tmp_path):
    important_file = tmp_path / "settings.json"
    normal_file = tmp_path / "photo.jpg"

    important_file.write_text('{"theme": "dark"}')
    normal_file.write_text("image")

    organizer = FileOrganizer(excluded_paths=[important_file])
    operations = organizer.preview(tmp_path)

    assert len(operations) == 1
    assert operations[0].source == normal_file
    assert important_file.exists()


def test_automatically_excludes_history_database(tmp_path):
    database = tmp_path / "history.db"

    history = HistoryManager(database)
    organizer = FileOrganizer(history_manager=history)

    image = tmp_path / "photo.jpg"
    image.write_text("image")

    result = organizer.organize(tmp_path, confirm=True)

    assert len(result.moved_files) == 1
    assert not image.exists()
    assert database.exists()


def test_requires_confirmation(tmp_path):
    file = tmp_path / "notes.pdf"
    file.write_text("document")

    organizer = FileOrganizer()

    with pytest.raises(PermissionError):
        organizer.organize(tmp_path)

    assert file.exists()


def test_organizes_files(tmp_path):
    image = tmp_path / "photo.jpg"
    document = tmp_path / "notes.pdf"

    image.write_text("image")
    document.write_text("document")

    result = FileOrganizer().organize(tmp_path, confirm=True)

    assert len(result.moved_files) == 2
    assert not result.errors
    assert (tmp_path / "Images" / "photo.jpg").exists()
    assert (tmp_path / "Documents" / "notes.pdf").exists()


def test_prevents_overwriting(tmp_path):
    image = tmp_path / "photo.jpg"
    image.write_text("new image")

    image_folder = tmp_path / "Images"
    image_folder.mkdir()

    existing_file = image_folder / "photo.jpg"
    existing_file.write_text("existing image")

    result = FileOrganizer().organize(tmp_path, confirm=True)

    assert len(result.moved_files) == 1
    assert existing_file.read_text() == "existing image"
    assert (image_folder / "photo_1.jpg").exists()


def test_handles_multiple_same_category_files(tmp_path):
    first = tmp_path / "first.jpg"
    second = tmp_path / "second.png"

    first.write_text("one")
    second.write_text("two")

    result = FileOrganizer().organize(tmp_path, confirm=True)

    assert len(result.moved_files) == 2
    assert (tmp_path / "Images" / "first.jpg").exists()
    assert (tmp_path / "Images" / "second.png").exists()


def test_rejects_missing_directory(tmp_path):
    organizer = FileOrganizer()

    with pytest.raises(FileNotFoundError):
        organizer.preview(tmp_path / "missing")


def test_rejects_file_as_directory(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("test")

    organizer = FileOrganizer()

    with pytest.raises(NotADirectoryError):
        organizer.preview(file)


def test_ignores_folders(tmp_path):
    folder = tmp_path / "MyFolder"
    folder.mkdir()

    file_inside = folder / "notes.txt"
    file_inside.write_text("important content")

    organizer = FileOrganizer()
    operations = organizer.preview(tmp_path)

    assert len(operations) == 0
    assert folder.exists()
    assert file_inside.exists()


def test_organizer_records_file_movements(tmp_path):
    database = tmp_path / ".app_data" / "history.db"

    history = HistoryManager(database)
    organizer = FileOrganizer(history_manager=history)

    image = tmp_path / "photo.jpg"
    image.write_text("image content")

    result = organizer.organize(tmp_path, confirm=True)
    entries = history.get_history()

    assert len(result.moved_files) == 1
    assert len(entries) == 1
    assert entries[0].source == str(image)
    assert entries[0].destination == str(
        tmp_path / "Images" / "photo.jpg"
    )


def test_organizer_history_supports_undo(tmp_path):
    database = tmp_path / "history.db"

    history = HistoryManager(database)
    organizer = FileOrganizer(history_manager=history)

    original = tmp_path / "document.pdf"
    original.write_text("document content")

    organizer.organize(tmp_path, confirm=True)

    entries = history.get_history()

    assert len(entries) == 1

    history.undo_move(entries[0].id)

    assert original.exists()
    assert original.read_text() == "document content"


def test_rolls_back_movement_when_history_fails(tmp_path):
    class FailingHistory:
        def record_move(self, source, destination):
            raise RuntimeError("Simulated database failure")

    original = tmp_path / "photo.jpg"
    original.write_text("important image")

    organizer = FileOrganizer(history_manager=FailingHistory())
    result = organizer.organize(tmp_path, confirm=True)

    assert original.exists()
    assert original.read_text() == "important image"
    assert len(result.moved_files) == 0
    assert len(result.errors) == 1


def test_reports_error_when_rollback_fails(tmp_path, monkeypatch):
    class FailingHistory:
        def record_move(self, source, destination):
            raise RuntimeError("History failure")

    original = tmp_path / "photo.jpg"
    original.write_text("image")

    real_move = organizer_module.shutil.move
    calls = 0

    def controlled_move(source, destination):
        nonlocal calls
        calls += 1

        if calls == 2:
            raise OSError("Rollback failure")

        return real_move(source, destination)

    monkeypatch.setattr(
        organizer_module.shutil,
        "move",
        controlled_move
    )

    organizer = FileOrganizer(history_manager=FailingHistory())
    result = organizer.organize(tmp_path, confirm=True)

    assert len(result.moved_files) == 0
    assert len(result.errors) == 1
    assert "Rollback failed" in result.errors[0]
    assert "History failure" in result.errors[0]
    assert "Rollback failure" in result.errors[0]


# Additional safety tests


def test_handles_empty_directory(tmp_path):
    organizer = FileOrganizer()

    operations = organizer.preview(tmp_path)

    assert operations == []


def test_does_not_overwrite_destination_created_after_preview(
    tmp_path,
    monkeypatch
):
    source = tmp_path / "photo.jpg"
    source.write_text("original image")

    organizer = FileOrganizer()
    original_preview = organizer.preview

    def preview_then_create_destination(directory):
        operations = original_preview(directory)

        destination = operations[0].destination
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text("existing image")

        return operations

    monkeypatch.setattr(
        organizer,
        "preview",
        preview_then_create_destination
    )

    result = organizer.organize(tmp_path, confirm=True)

    assert len(result.moved_files) == 0
    assert len(result.errors) == 1
    assert source.exists()
    assert source.read_text() == "original image"
    assert (
        tmp_path / "Images" / "photo.jpg"
    ).read_text() == "existing image"


def test_handles_source_disappearing_after_preview(
    tmp_path,
    monkeypatch
):
    source = tmp_path / "photo.jpg"
    source.write_text("image")

    organizer = FileOrganizer()
    original_preview = organizer.preview

    def preview_then_remove_source(directory):
        operations = original_preview(directory)
        source.unlink()
        return operations

    monkeypatch.setattr(
        organizer,
        "preview",
        preview_then_remove_source
    )

    result = organizer.organize(tmp_path, confirm=True)

    assert len(result.moved_files) == 0
    assert len(result.errors) == 1
    assert not source.exists()


def test_excludes_directory_and_its_contents(tmp_path):
    protected_dir = tmp_path / "protected"
    protected_dir.mkdir()

    protected_file = protected_dir / "notes.txt"
    protected_file.write_text("important")

    normal_file = tmp_path / "photo.jpg"
    normal_file.write_text("image")

    organizer = FileOrganizer(
        excluded_paths=[protected_dir]
    )

    operations = organizer.preview(tmp_path)

    assert len(operations) == 1
    assert operations[0].source == normal_file
    assert protected_file.exists()


def test_rejects_nonexistent_directory_during_organization(tmp_path):
    organizer = FileOrganizer()

    with pytest.raises(FileNotFoundError):
        organizer.organize(
            tmp_path / "missing",
            confirm=True
        )
