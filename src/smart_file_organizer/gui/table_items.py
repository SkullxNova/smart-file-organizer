from PySide6.QtWidgets import QTableWidgetItem


class SortableItem(QTableWidgetItem):
    """Table item that shows text but sorts by a separate value."""

    def __init__(self, text, sort_key):
        super().__init__(text)
        self.sort_key = sort_key

    def __lt__(self, other):
        if isinstance(other, SortableItem):
            return self.sort_key < other.sort_key

        return super().__lt__(other)
