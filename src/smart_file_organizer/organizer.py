
from dataclasses import dataclass
from pathlib import Path
import shutil

from smart_file_organizer.categorizer import FileCategorizer


@dataclass(frozen=True)
class MoveOperation:
    """Describes a planned file movement."""

    source: Path
    destination: Path


@dataclass
class OrganizationResult:
    """Stores the results of an organization operation."""

    moved_files: list[MoveOperation]
    errors: list[str]


class FileOrganizer:
    """Organizes files safely into category folders."""

    def __init__(
        self,
        categorizer=None,
        history_manager=None,
        excluded_paths=None
    ):
        self.categorizer = categorizer or FileCategorizer()
        self.history_manager = history_manager

        self.excluded_paths = {
            Path(path).resolve()
            for path in (excluded_paths or [])
        }

                # Automatically protect the history database when available.
        if history_manager is not None:
            database_path = getattr(
                history_manager,
                "database_path",
                None
            )

            if database_path is not None:
                self.excluded_paths.add(
                    Path(database_path).resolve()
                )

    def _is_excluded(self, path: Path) -> bool:
        """Check whether a file is inside an excluded path."""

        resolved_path = path.resolve()

        for excluded in self.excluded_paths:
            if resolved_path == excluded:
                return True

            try:
                resolved_path.relative_to(excluded)
                return True
            except ValueError:
                continue

        return False

    def preview(self, directory: str | Path) -> list[MoveOperation]:
        """Preview planned file movements without changing files."""

        root = Path(directory)

        if not root.exists():
            raise FileNotFoundError(root)

        if not root.is_dir():
            raise NotADirectoryError(root)

        operations = []

        for source in root.iterdir():
            if not source.is_file() or source.is_symlink():
                continue

            if self._is_excluded(source):
                continue

            category = self.categorizer.categorize(source)
            destination_folder = root / category
            destination = destination_folder / source.name

            counter = 1

            while destination.exists() or any(
                operation.destination == destination
                for operation in operations
            ):
                destination = destination_folder / (
                    f"{source.stem}_{counter}{source.suffix}"
                )
                counter += 1

            operations.append(
                MoveOperation(
                    source=source,
                    destination=destination
                )
            )

        return operations

    def organize(
        self,
        directory: str | Path,
        confirm: bool = False
    ) -> OrganizationResult:
        """Move files and record successful movements in history."""

        if not confirm:
            raise PermissionError(
                "Organization requires explicit confirmation."
            )

        operations = self.preview(directory)

        moved_files = []
        errors = []

        for operation in operations:
            try:
                operation.destination.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                if operation.destination.exists():
                    raise FileExistsError(operation.destination)

                shutil.move(
                    str(operation.source),
                    str(operation.destination)
                )

                if self.history_manager is not None:
                    try:
                        self.history_manager.record_move(
                            operation.source,
                            operation.destination
                        )

                    except Exception as history_error:
                        try:
                            shutil.move(
                                str(operation.destination),
                                str(operation.source)
                            )

                        except OSError as rollback_error:
                            errors.append(
                                f"History failed: {history_error}. "
                                f"Rollback failed: {rollback_error}"
                            )

                        else:
                            errors.append(
                                f"Movement rolled back because history "
                                f"could not be saved: {history_error}"
                            )

                        continue

                moved_files.append(operation)

            except OSError as error:
                errors.append(
                    f"{operation.source}: {error}"
                )

        return OrganizationResult(
            moved_files=moved_files,
            errors=errors
        )
