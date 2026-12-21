
from smart_file_organizer.analyzer import FileAnalyzer


def test_analyzes_file_categories(tmp_path):
    (tmp_path / "photo.jpg").write_bytes(b"image")
    (tmp_path / "notes.pdf").write_bytes(b"document")
    (tmp_path / "song.mp3").write_bytes(b"audio")

    analyzer = FileAnalyzer()
    result = analyzer.analyze(tmp_path)

    categories = {
        item.category for item in result.files
    }

    assert categories == {"Images", "Documents", "Audio"}


def test_total_file_count(tmp_path):
    (tmp_path / "one.txt").write_text("A")
    (tmp_path / "two.jpg").write_text("B")

    result = FileAnalyzer().analyze(tmp_path)

    assert result.total_files == 2


def test_total_storage_size(tmp_path):
    (tmp_path / "one.txt").write_bytes(b"12345")
    (tmp_path / "two.jpg").write_bytes(b"123")

    result = FileAnalyzer().analyze(tmp_path)

    assert result.total_size_bytes == 8


def test_category_summary(tmp_path):
    (tmp_path / "one.jpg").write_bytes(b"123")
    (tmp_path / "two.png").write_bytes(b"12345")
    (tmp_path / "notes.pdf").write_bytes(b"12")

    result = FileAnalyzer().analyze(tmp_path)

    summary = {
        item.category: item
        for item in result.category_summary()
    }

    assert summary["Images"].file_count == 2
    assert summary["Images"].total_size_bytes == 8
    assert summary["Documents"].file_count == 1


def test_recursive_analysis(tmp_path):
    folder = tmp_path / "subfolder"
    folder.mkdir()

    (folder / "photo.jpg").write_bytes(b"image")

    result = FileAnalyzer().analyze(
        tmp_path,
        recursive=True
    )

    assert result.total_files == 1
    assert result.files[0].category == "Images"
