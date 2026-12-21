from smart_file_organizer.duplicate_detector import DuplicateDetector


def test_detects_duplicate_files(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"

    file1.write_text("Hello World")
    file2.write_text("Hello World")

    detector = DuplicateDetector()
    result = detector.find_duplicates([file1, file2])

    assert len(result) == 1
    assert len(result[0].files) == 2


def test_ignores_different_files(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"

    file1.write_text("Hello")
    file2.write_text("World")

    result = DuplicateDetector().find_duplicates([file1, file2])

    assert result == []


def test_calculates_wasted_storage(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"
    file3 = tmp_path / "third.txt"

    file1.write_bytes(b"12345")
    file2.write_bytes(b"12345")
    file3.write_bytes(b"12345")

    result = DuplicateDetector().find_duplicates(
        [file1, file2, file3]
    )

    assert result[0].wasted_space_bytes == 10


def test_ignores_missing_files(tmp_path):
    missing_file = tmp_path / "missing.txt"

    result = DuplicateDetector().find_duplicates([missing_file])

    assert result == []


def test_hash_is_consistent(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"

    file1.write_text("Same content")
    file2.write_text("Same content")

    detector = DuplicateDetector()

    assert detector.calculate_hash(file1) == detector.calculate_hash(file2)