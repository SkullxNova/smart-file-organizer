from dataclasses import dataclass
from pathlib import Path
import hashlib


@dataclass(frozen=True)
class DuplicateGroup:
    """Stores files that have identical content."""

    file_hash: str
    files: list[Path]
    wasted_space_bytes: int


class DuplicateDetector:
    """Detects duplicate files using SHA-256 hashing."""

    def __init__(self):
        # Files that could not be read during the latest search.
        self.errors: list[str] = []

    def calculate_hash(
        self,
        file_path: str | Path,
        chunk_size: int = 1024 * 1024
    ) -> str:
        """Calculate a file's SHA-256 hash."""

        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:
            while chunk := file.read(chunk_size):
                sha256.update(chunk)

        return sha256.hexdigest()

    def find_duplicates(
        self,
        files: list[str | Path]
    ) -> list[DuplicateGroup]:

        hash_groups = {}
        sizes = {}
        self.errors = []

        for file_path in files:
            path = Path(file_path)

            try:
                if not path.is_file():
                    continue

                size = path.stat().st_size
                file_hash = self.calculate_hash(path)

            except OSError as error:
                self.errors.append(f"{path}: {error}")
                continue

            sizes[file_hash] = size
            hash_groups.setdefault(file_hash, []).append(path)

        duplicates = []

        for file_hash, paths in hash_groups.items():
            if len(paths) < 2:
                continue

            file_size = sizes[file_hash]

            duplicates.append(
                DuplicateGroup(
                    file_hash=file_hash,
                    files=paths,
                    wasted_space_bytes=file_size * (len(paths) - 1)
                )
            )

        return duplicates