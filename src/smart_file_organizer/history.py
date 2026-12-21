
import sqlite3
import shutil

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class HistoryEntry:
    """Represents a recorded file movement."""

    id: int
    source: str
    destination: str
    moved_at: str
    undone: bool


class HistoryManager:
    """Stores and manages file organization history."""

    def __init__(self, database_path):
        self.database_path = Path(database_path)

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize_database()

    def _connect(self):
        """Create a database connection."""

        return sqlite3.connect(self.database_path)

    def _initialize_database(self):
        """Create the history table if it does not exist."""

        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    destination TEXT NOT NULL,
                    moved_at TEXT NOT NULL,
                    undone INTEGER NOT NULL DEFAULT 0
                )
            """)

    def record_move(self, source, destination):
        """Record a successfully completed file movement."""

        moved_at = datetime.now().isoformat(timespec="seconds")

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO history (
                    source, destination, moved_at
                )
                VALUES (?, ?, ?)
                """,
                (str(source), str(destination), moved_at)
            )

            return cursor.lastrowid

    def get_history(self):
        """Return all recorded movements, newest first."""

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, source, destination, moved_at, undone
                FROM history
                ORDER BY id DESC
                """
            ).fetchall()

        return [
            HistoryEntry(
                id=row[0],
                source=row[1],
                destination=row[2],
                moved_at=row[3],
                undone=bool(row[4])
            )
            for row in rows
        ]

    def undo_move(self, history_id):
        """Safely reverse a previously recorded file movement."""

        if (
            isinstance(history_id, bool)
            or not isinstance(history_id, int)
            or history_id <= 0
        ):
            raise ValueError("Invalid history ID.")

        connection = self._connect()
        file_moved = False
        source = None
        destination = None

        try:
            # Lock the database transaction against competing writers.
            connection.execute("BEGIN IMMEDIATE")

            row = connection.execute(
                """
                SELECT source, destination, undone
                FROM history
                WHERE id = ?
                """,
                (history_id,)
            ).fetchone()

            if row is None:
                raise ValueError("History entry not found.")

            source = Path(row[0])
            destination = Path(row[1])

            if bool(row[2]):
                raise ValueError(
                    "This movement has already been undone."
                )

            if not destination.is_file():
                raise FileNotFoundError(
                    f"Moved file not found: {destination}"
                )

            if source.exists():
                raise FileExistsError(
                    f"Original location already contains a file: {source}"
                )

            source.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # Move the file while the database transaction is active.
            shutil.move(
                str(destination),
                str(source)
            )

            file_moved = True

            cursor = connection.execute(
                """
                UPDATE history
                SET undone = 1
                WHERE id = ? AND undone = 0
                """,
                (history_id,)
            )

            if cursor.rowcount != 1:
                raise RuntimeError(
                    "History entry could not be updated."
                )

            connection.commit()

            return True

        except Exception as error:
            try:
                connection.rollback()
            except sqlite3.Error:
                pass

            if file_moved:
                try:
                    destination.parent.mkdir(
                        parents=True,
                        exist_ok=True
                    )

                    if destination.exists():
                        raise FileExistsError(
                            "Cannot restore the moved file because "
                            f"the destination is occupied: {destination}"
                        )

                    shutil.move(
                        str(source),
                        str(destination)
                    )

                except OSError as rollback_error:
                    raise RuntimeError(
                        "Undo failed and the file could not be "
                        f"restored to its previous location. "
                        f"Original error: {error}. "
                        f"Recovery error: {rollback_error}"
                    ) from error

            raise

        finally:
            connection.close()
