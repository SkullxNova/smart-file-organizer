
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import os


@dataclass(frozen=True)
class FileInfo:
    """Stores information about a discovered file."""

    name: str
    path: Path
    extension: str
    size_bytes: int
    modified_at: datetime


@dataclass(frozen=True)
class ScanError:
    """Stores information about a scanning error."""

    path: Path
    message: str


@dataclass
class ScanResult:
    """Contains all files and errors discovered during a scan."""

    files: list[FileInfo]
    errors: list[ScanError]

    @property
    def total_files(self) -> int:
        return len(self.files)

    @property
    def total_size_bytes(self) -> int:
        return sum(file.size_bytes for file in self.files)


class FileScanner:
    """Scans directories without modifying their contents."""

    def scan_directory(
        self,
        directory: str | Path,
        recursive: bool = False
    ) -> ScanResult:

        root = Path(directory)

        files: list[FileInfo] = []
        errors: list[ScanError] = []

        if not root.exists():
            raise FileNotFoundError(f"Directory not found: {root}")

        if not root.is_dir():
            raise NotADirectoryError(f"Not a directory: {root}")

        def scan_folder(folder: Path) -> None:
            try:
                with os.scandir(folder) as entries:
                    for entry in entries:
                        entry_path = Path(entry.path)

                        try:
                            if entry.is_symlink():
                                continue

                            if entry.is_dir(follow_symlinks=False):
                                if recursive:
                                    scan_folder(entry_path)
                                continue

                            if not entry.is_file(follow_symlinks=False):
                                continue

                            stat = entry.stat(follow_symlinks=False)

                            file_info = FileInfo(
                                name=entry.name,
                                path=entry_path,
                                extension=entry_path.suffix.lower(),
                                size_bytes=stat.st_size,
                                modified_at=datetime.fromtimestamp(
                                    stat.st_mtime
                                )
                            )

                            files.append(file_info)

                        except OSError as error:
                            errors.append(
                                ScanError(entry_path, str(error))
                            )

            except OSError as error:
                errors.append(ScanError(folder, str(error)))

        scan_folder(root)

        return ScanResult(files=files, errors=errors)
