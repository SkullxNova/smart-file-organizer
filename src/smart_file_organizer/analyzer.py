
from dataclasses import dataclass
from pathlib import Path

from smart_file_organizer.scanner import FileScanner, FileInfo, ScanError
from smart_file_organizer.categorizer import FileCategorizer


@dataclass(frozen=True)
class FileAnalysis:
    """Stores a file and its detected category."""

    file: FileInfo
    category: str


@dataclass(frozen=True)
class CategorySummary:
    """Stores statistics for one file category."""

    category: str
    file_count: int
    total_size_bytes: int


@dataclass
class AnalysisResult:
    """Contains the complete categorized scan report."""

    files: list[FileAnalysis]
    errors: list[ScanError]

    @property
    def total_files(self) -> int:
        return len(self.files)

    @property
    def total_size_bytes(self) -> int:
        return sum(item.file.size_bytes for item in self.files)

    def category_summary(self) -> list[CategorySummary]:
        summaries = {}

        for item in self.files:
            category = item.category

            if category not in summaries:
                summaries[category] = {
                    "count": 0,
                    "size": 0
                }

            summaries[category]["count"] += 1
            summaries[category]["size"] += item.file.size_bytes

        return [
            CategorySummary(
                category=category,
                file_count=values["count"],
                total_size_bytes=values["size"]
            )
            for category, values in sorted(summaries.items())
        ]


class FileAnalyzer:
    """Combines scanning and categorization."""

    def __init__(
        self,
        scanner: FileScanner | None = None,
        categorizer: FileCategorizer | None = None
    ):
        self.scanner = scanner or FileScanner()
        self.categorizer = categorizer or FileCategorizer()

    def analyze(
        self,
        directory: str | Path,
        recursive: bool = False
    ) -> AnalysisResult:

        scan_result = self.scanner.scan_directory(
            directory,
            recursive=recursive
        )

        analyzed_files = []

        for file_info in scan_result.files:
            category = self.categorizer.categorize(file_info.path)

            analyzed_files.append(
                FileAnalysis(
                    file=file_info,
                    category=category
                )
            )

        return AnalysisResult(
            files=analyzed_files,
            errors=scan_result.errors
        )
