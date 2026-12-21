
from pathlib import Path


class FileCategorizer:
    """Identifies file categories using their extensions."""

    DEFAULT_CATEGORIES = {
        "Images": {
            ".jpg", ".jpeg", ".png", ".gif",
            ".webp", ".bmp", ".svg", ".ico"
        },
        "Documents": {
            ".pdf", ".doc", ".docx", ".txt",
            ".xlsx", ".xls", ".ppt", ".pptx",
            ".csv", ".rtf"
        },
        "Videos": {
            ".mp4", ".mkv", ".avi", ".mov",
            ".wmv", ".webm"
        },
        "Audio": {
            ".mp3", ".wav", ".flac",
            ".aac", ".ogg", ".m4a"
        },
        "Archives": {
            ".zip", ".rar", ".7z",
            ".tar", ".gz"
        }
    }

    def __init__(self, categories=None):
        self.categories = categories or self.DEFAULT_CATEGORIES

        self.extension_map = {}

        for category, extensions in self.categories.items():
            for extension in extensions:
                normalized = extension.lower()

                if not normalized.startswith("."):
                    normalized = "." + normalized

                self.extension_map[normalized] = category

    def categorize(self, file_path: str | Path) -> str:
        """Return the category of a file."""

        extension = Path(file_path).suffix.lower()

        return self.extension_map.get(extension, "Others")
