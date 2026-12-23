
from pathlib import Path
import re


class FileCategorizer:
    """Identifies file categories using configurable extensions."""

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
        },
        "Applications": {
            ".exe", ".msi"
        }
    }

    # Windows does not allow folders with these names.
    RESERVED_FOLDER_NAMES = frozenset(
        {"con", "prn", "aux", "nul"}
        | {f"com{number}" for number in range(1, 10)}
        | {f"lpt{number}" for number in range(1, 10)}
    )

    def __init__(self, categories=None):
        source = (
            self.DEFAULT_CATEGORIES
            if categories is None
            else categories
        )

        self.categories = {}
        self.extension_map = {}

        self.set_categories(source)

    @staticmethod
    def normalize_extension(extension: str) -> str:
        """Normalize and validate a file extension."""

        if not isinstance(extension, str):
            raise ValueError("Extension must be text.")

        extension = extension.strip().lower()

        if not extension:
            raise ValueError("Extension cannot be empty.")

        if not extension.startswith("."):
            extension = "." + extension

        if not re.fullmatch(r"\.[a-z0-9][a-z0-9._+-]*", extension):
            raise ValueError(
                f"Invalid file extension: {extension}"
            )

        return extension

    @staticmethod
    def validate_category_name(name: str) -> str:
        """Validate and normalize a category name."""

        if not isinstance(name, str):
            raise ValueError("Category name must be text.")

        name = name.strip()

        if not name:
            raise ValueError("Category name cannot be empty.")

        if name.lower() == "others":
            raise ValueError("'Others' is a reserved category name.")

        if name.casefold() in FileCategorizer.RESERVED_FOLDER_NAMES:
            raise ValueError(
                f"'{name}' is reserved by Windows and cannot be used."
            )

        if not re.fullmatch(r"[A-Za-z0-9 _-]+", name):
            raise ValueError(
                "Category names can contain letters, numbers, "
                "spaces, underscores, and hyphens only."
            )

        return name

    def _find_category(self, name):
        """Find a category without considering capitalization."""

        if not isinstance(name, str):
            return None

        normalized = name.strip().casefold()

        for category in self.categories:
            if category.casefold() == normalized:
                return category

        return None

    def set_categories(self, categories):
        """Replace all categories after validating their extensions."""

        if not isinstance(categories, dict):
            raise ValueError("Categories must be a dictionary.")

        validated = {}
        extension_map = {}
        category_names = set()

        for raw_name, raw_extensions in categories.items():
            name = self.validate_category_name(raw_name)
            normalized_name = name.casefold()

            if normalized_name in category_names:
                raise ValueError(
                    f"Duplicate category name: {name}"
                )

            category_names.add(normalized_name)

            if not isinstance(raw_extensions, (list, set, tuple)):
                raise ValueError(
                    f"Extensions for {name} must be a list or set."
                )

            validated_extensions = set()

            for raw_extension in raw_extensions:
                extension = self.normalize_extension(raw_extension)

                if extension in extension_map:
                    raise ValueError(
                        f"{extension} is already assigned to "
                        f"{extension_map[extension]}."
                    )

                extension_map[extension] = name
                validated_extensions.add(extension)

            validated[name] = validated_extensions

        # Replace existing data only after all validation succeeds.
        self.categories = validated
        self.extension_map = extension_map

    def add_category(self, name: str):
        """Create a new empty category."""

        name = self.validate_category_name(name)

        if self._find_category(name) is not None:
            raise ValueError(
                f"Category already exists: {name}"
            )

        self.categories[name] = set()

    def remove_category(self, name: str):
        """Remove an existing category."""

        actual_name = self._find_category(name)

        if actual_name is None:
            raise ValueError(
                f"Category does not exist: {name}"
            )

        del self.categories[actual_name]
        self._rebuild_extension_map()

    def add_extension(self, category: str, extension: str):
        """Assign an extension to an existing category."""

        actual_category = self._find_category(category)

        if actual_category is None:
            raise ValueError(
                f"Category does not exist: {category}"
            )

        extension = self.normalize_extension(extension)

        if extension in self.extension_map:
            raise ValueError(
                f"{extension} is already assigned to "
                f"{self.extension_map[extension]}."
            )

        self.categories[actual_category].add(extension)
        self.extension_map[extension] = actual_category

    def remove_extension(self, category: str, extension: str):
        """Remove an extension from a category."""

        actual_category = self._find_category(category)

        if actual_category is None:
            raise ValueError(
                f"Category does not exist: {category}"
            )

        extension = self.normalize_extension(extension)

        if extension not in self.categories[actual_category]:
            raise ValueError(
                f"{extension} is not assigned to {actual_category}."
            )

        self.categories[actual_category].remove(extension)
        self.extension_map.pop(extension, None)

    def _rebuild_extension_map(self):
        """Rebuild the extension lookup after category changes."""

        self.extension_map = {
            extension: category
            for category, extensions in self.categories.items()
            for extension in extensions
        }

    def get_categories(self) -> dict:
        """Return a copy of the current categories."""

        return {
            category: set(extensions)
            for category, extensions in self.categories.items()
        }

    def categorize(self, file_path: str | Path) -> str:
        """Return the category of a file."""

        if not isinstance(file_path, (str, Path)):
            raise ValueError("File path must be text or a Path.")

        try:
            extension = Path(file_path).suffix.lower()
        except (TypeError, ValueError, OSError) as error:
            raise ValueError("Invalid file path.") from error

        return self.extension_map.get(extension, "Others")
