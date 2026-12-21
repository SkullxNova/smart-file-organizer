
from smart_file_organizer.categorizer import FileCategorizer


def test_image_categorization():
    categorizer = FileCategorizer()

    assert categorizer.categorize("photo.jpg") == "Images"


def test_document_categorization():
    categorizer = FileCategorizer()

    assert categorizer.categorize("assignment.pdf") == "Documents"


def test_video_categorization():
    categorizer = FileCategorizer()

    assert categorizer.categorize("movie.mp4") == "Videos"


def test_audio_categorization():
    categorizer = FileCategorizer()

    assert categorizer.categorize("song.mp3") == "Audio"


def test_archive_categorization():
    categorizer = FileCategorizer()

    assert categorizer.categorize("backup.zip") == "Archives"


def test_unknown_extension():
    categorizer = FileCategorizer()

    assert categorizer.categorize("program.xyz") == "Others"


def test_case_insensitive_extensions():
    categorizer = FileCategorizer()

    assert categorizer.categorize("PHOTO.JPG") == "Images"


def test_custom_categories():
    categorizer = FileCategorizer({
        "Code": {".py", ".java"}
    })

    assert categorizer.categorize("main.py") == "Code"
    assert categorizer.categorize("main.java") == "Code"
