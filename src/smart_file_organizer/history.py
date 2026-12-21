import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import shutil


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
        return sqlite3.connect(self.database_path)

    def _initialize_database(self):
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

        with self._connect() as connection:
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
        already_undone = bool(row[2])

        if already_undone:
            raise ValueError("This movement has already been undone.")

        if not destination.is_file():
            raise FileNotFoundError(
                f"Moved file not found: {destination}"
            )

        if source.exists():
            raise FileExistsError(
                f"Original location already contains a file: {source}"
            )

        source.parent.mkdir(parents=True, exist_ok=True)

        shutil.move(str(destination), str(source))

        with self._connect() as connection:
            connection.execute(
                """
                UPDATE history
                SET undone = 1
                WHERE id = ?
                """,
                (history_id,)
            )

        return True