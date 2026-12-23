from PySide6.QtCore import Qt, QRectF, QVariantAnimation, QEasingCurve
from PySide6.QtGui import QColor, QPainter, QPen, QFont
from PySide6.QtWidgets import QWidget

COLORS = {
    "Images": "#22D3EE", "Documents": "#3B82F6", "Videos": "#8B5CF6",
    "Audio": "#2DD4BF", "Archives": "#FBBF24", "Applications": "#F472B6",
}


def readable_size(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


class DoughnutChart(QWidget):
    """Animated chart of files by category, with hover details."""

    def __init__(self):
        super().__init__()
        self.items, self.hover, self.progress = [], -1, 1.0
        self.setMinimumHeight(250)
        self.setMouseTracking(True)
        self.animation = QVariantAnimation(self)
        self.animation.setStartValue(0.0)
        self.animation.setEndValue(1.0)
        self.animation.setDuration(700)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self._step)

    def _step(self, value):
        self.progress = value
        self.update()

    def set_data(self, summaries):
        self.items = sorted(summaries, key=lambda s: -s.file_count)
        self.hover = -1
        self.animation.start()

    def mouseMoveEvent(self, event):
        x, y = event.position().x(), event.position().y()
        row = int((y - 16) // 28)
        self.hover = row if x > 260 and 0 <= row < len(self.items) else -1
        self.update()

    def leaveEvent(self, event):
        self.hover = -1
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        total = sum(s.file_count for s in self.items)

        if not total:
            painter.setPen(QColor("#94A3B8"))
            painter.drawText(
                self.rect(), Qt.AlignmentFlag.AlignCenter,
                "Scan a folder to see what it contains."
            )
            return

        ring = QRectF(30, 30, 190, 190)
        angle = 90.0

        for index, item in enumerate(self.items):
            color = QColor(COLORS.get(item.category, "#64748B"))
            span = 360 * item.file_count / total * self.progress
            width = 34 if index == self.hover else 24
            pen = QPen(color, width)
            pen.setCapStyle(Qt.PenCapStyle.FlatCap)
            painter.setPen(pen)
            painter.drawArc(ring, int(angle * 16), int(-span * 16))
            angle -= span

            y = 16 + index * 28
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(QRectF(270, y + 8, 10, 10), 3, 3)
            painter.setPen(QColor(
                "#FFFFFF" if index == self.hover else "#B6C2D4"
            ))
            painter.drawText(
                QRectF(290, y, self.width() - 290, 26),
                Qt.AlignmentFlag.AlignVCenter,
                f"{item.category}:  {item.file_count} files  |  "
                f"{item.file_count / total:.1%}  |  "
                f"{readable_size(item.total_size_bytes)}"
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)

        chosen = self.items[self.hover] if self.hover >= 0 else None
        painter.setPen(QColor("#F8FAFC"))
        painter.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        painter.drawText(
            ring, Qt.AlignmentFlag.AlignCenter,
            str(chosen.file_count if chosen else total)
        )
        painter.setFont(QFont("Segoe UI", 9))
        painter.drawText(
            ring.translated(0, 28), Qt.AlignmentFlag.AlignCenter,
            chosen.category if chosen else "files"
        )