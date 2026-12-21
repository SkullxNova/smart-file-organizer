
import pytest

from smart_file_organizer.scanner import FileScanner


def test_scans_files(tmp_path):
    sample_file = tmp_path / "hello.txt"
    sample_file.write_text("Hello World")

    scanner = FileScanner()
    result = scanner.scan_directory(tmp_path)

    assert result.total_files == 1
    assert result.files[0].name == "hello.txt"
    assert result.files[0].extension == ".txt"
    assert result.files[0].size_bytes == 11


def test_scans_multiple_files(tmp_path):
    (tmp_path / "image.png").write_bytes(b"image")
    (tmp_path / "document.pdf").write_bytes(b"document")

    scanner = FileScanner()
    result = scanner.scan_directory(tmp_path)

    assert result.total_files == 2


def test_does_not_scan_subfolders_by_default(tmp_path):
    subfolder = tmp_path / "subfolder"
    subfolder.mkdir()

    (subfolder / "hidden.txt").write_text("Test")

    scanner = FileScanner()
    result = scanner.scan_directory(tmp_path)

    assert result.total_files == 0


def test_recursive_scanning(tmp_path):
    subfolder = tmp_path / "subfolder"
    subfolder.mkdir()

    (subfolder / "document.txt").write_text("Test")

    scanner = FileScanner()
    result = scanner.scan_directory(tmp_path, recursive=True)

    assert result.total_files == 1


def test_calculates_total_size(tmp_path):
    (tmp_path / "first.txt").write_bytes(b"12345")
    (tmp_path / "second.txt").write_bytes(b"123")

    scanner = FileScanner()
    result = scanner.scan_directory(tmp_path)

    assert result.total_size_bytes == 8


def test_missing_directory(tmp_path):
    scanner = FileScanner()

    with pytest.raises(FileNotFoundError):
        scanner.scan_directory(tmp_path / "missing")


def test_rejects_file_as_directory(tmp_path):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("Test")

    scanner = FileScanner()

    with pytest.raises(NotADirectoryError):
        scanner.scan_directory(sample_file)
