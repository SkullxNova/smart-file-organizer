
import pytest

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


def test_extension_normalization():
    categorizer = FileCategorizer({"Code": {"PY"}})
    assert categorizer.categorize("main.py") == "Code"


def test_invalid_extension_rejected():
    with pytest.raises(ValueError):
        FileCategorizer({"Code": {"!!!"}})


def test_duplicate_extensions_rejected():
    with pytest.raises(ValueError):
        FileCategorizer({
            "Code": {".py"},
            "Programming": {".PY"}
        })


def test_others_category_is_reserved():
    with pytest.raises(ValueError):
        FileCategorizer({"Others": {".xyz"}})


def test_empty_category_name_rejected():
    with pytest.raises(ValueError):
        FileCategorizer({"   ": {".py"}})


def test_invalid_category_characters_rejected():
    with pytest.raises(ValueError):
        FileCategorizer({"Code@Files": {".py"}})


def test_get_categories_returns_independent_copy():
    categorizer = FileCategorizer()
    categories = categorizer.get_categories()

    categories["Images"].clear()

    assert categorizer.categorize("photo.jpg") == "Images"


def test_add_invalid_extension_rejected():
    categorizer = FileCategorizer({"Code": set()})

    with pytest.raises(ValueError):
        categorizer.add_extension("Code", "!!!")


def test_add_duplicate_extension_rejected():
    categorizer = FileCategorizer({"Code": {".py"}})

    with pytest.raises(ValueError):
        categorizer.add_extension("Code", ".PY")


def test_unknown_category_rejected():
    categorizer = FileCategorizer({"Code": {".py"}})

    with pytest.raises(ValueError):
        categorizer.add_extension("Unknown", ".java")


def test_remove_extension_updates_categorization():
    categorizer = FileCategorizer({"Code": {".py"}})

    categorizer.remove_extension("Code", ".py")

    assert categorizer.categorize("main.py") == "Others"


# Case-insensitive category tests


def test_duplicate_category_names_case_insensitive():
    with pytest.raises(ValueError):
        FileCategorizer({
            "Programming": {".py"},
            "programming": {".java"}
        })


def test_add_category_rejects_different_capitalization():
    categorizer = FileCategorizer({"Programming": set()})

    with pytest.raises(ValueError):
        categorizer.add_category("programming")


def test_remove_category_case_insensitive():
    categorizer = FileCategorizer({
        "Programming": {".py"}
    })

    categorizer.remove_category("PROGRAMMING")

    assert categorizer.categorize("main.py") == "Others"


def test_add_extension_case_insensitive():
    categorizer = FileCategorizer({"Programming": set()})

    categorizer.add_extension("PROGRAMMING", ".py")

    assert categorizer.categorize("main.py") == "Programming"


def test_remove_extension_case_insensitive():
    categorizer = FileCategorizer({
        "Programming": {".py"}
    })

    categorizer.remove_extension("PROGRAMMING", ".py")

    assert categorizer.categorize("main.py") == "Others"


def test_invalid_update_preserves_existing_categories():
    categorizer = FileCategorizer({
        "Programming": {".py"}
    })

    original_categories = categorizer.get_categories()

    with pytest.raises(ValueError):
        categorizer.set_categories({
            "Programming": {".py"},
            "programming": {".java"}
        })

    assert categorizer.get_categories() == original_categories


def test_invalid_file_path_type_rejected():
    categorizer = FileCategorizer()

    with pytest.raises(ValueError):
        categorizer.categorize(123)
