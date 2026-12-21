import pytest

from smart_file_organizer.history import HistoryManager


def test_records_file_movement(tmp_path):
    manager = HistoryManager(tmp_path / "history.db")

    history_id = manager.record_move(
        tmp_path / "original.txt",
        tmp_path / "Documents" / "original.txt"
    )

    assert history_id == 1


def test_retrieves_history(tmp_path):
    manager = HistoryManager(tmp_path / "history.db")

    manager.record_move("original.txt", "Documents/original.txt")

    history = manager.get_history()

    assert len(history) == 1
    assert history[0].source == "original.txt"
    assert history[0].destination == "Documents/original.txt"
    assert history[0].undone is False


def test_history_persists_after_restart(tmp_path):
    database = tmp_path / "history.db"

    manager = HistoryManager(database)
    manager.record_move("first.txt", "Documents/first.txt")

    new_manager = HistoryManager(database)

    assert len(new_manager.get_history()) == 1


def test_undo_restores_file(tmp_path):
    manager = HistoryManager(tmp_path / "history.db")

    original = tmp_path / "original.txt"
    destination = tmp_path / "Documents" / "original.txt"

    destination.parent.mkdir()
    destination.write_text("Hello")

    history_id = manager.record_move(original, destination)

    assert manager.undo_move(history_id) is True

    assert original.exists()
    assert original.read_text() == "Hello"
    assert not destination.exists()


def test_undo_prevents_overwriting(tmp_path):
    manager = HistoryManager(tmp_path / "history.db")

    original = tmp_path / "original.txt"
    original.write_text("Existing content")

    destination = tmp_path / "Documents" / "original.txt"
    destination.parent.mkdir()
    destination.write_text("Moved content")

    history_id = manager.record_move(original, destination)

    with pytest.raises(FileExistsError):
        manager.undo_move(history_id)

    assert original.read_text() == "Existing content"
    assert destination.read_text() == "Moved content"


def test_prevents_double_undo(tmp_path):
    manager = HistoryManager(tmp_path / "history.db")

    original = tmp_path / "original.txt"
    destination = tmp_path / "Documents" / "original.txt"

    destination.parent.mkdir()
    destination.write_text("Hello")

    history_id = manager.record_move(original, destination)

    manager.undo_move(history_id)

    with pytest.raises(ValueError):
        manager.undo_move(history_id)


def test_rejects_unknown_history_id(tmp_path):
    manager = HistoryManager(tmp_path / "history.db")

    with pytest.raises(ValueError):
        manager.undo_move(999)


def test_rejects_missing_moved_file(tmp_path):
    manager = HistoryManager(tmp_path / "history.db")

    history_id = manager.record_move(
        tmp_path / "original.txt",
        tmp_path / "missing.txt"
    )

    with pytest.raises(FileNotFoundError):
        manager.undo_move(history_id)