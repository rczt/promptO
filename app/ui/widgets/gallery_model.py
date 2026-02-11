from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Optional

from PyQt6.QtCore import QAbstractListModel, QModelIndex, Qt
from PyQt6.QtGui import QImage


class Roles:
    """Custom roles for the gallery model."""

    PATH = Qt.ItemDataRole.UserRole + 1
    THUMB = Qt.ItemDataRole.UserRole + 2


@dataclass(slots=True)
class GalleryEntry:
    """Internal entry containing paths and cached thumbnail."""
    path: Path
    thumb: Optional[QImage] = None


class GalleryModel(QAbstractListModel):
    """Scalable gallery model backed by a list of image paths."""

    def __init__(self) -> None:
        super().__init__()
        self._items: List[GalleryEntry] = []

    def set_items(self, paths: List[Path]) -> None:
        """Replace model contents.

        :param paths: List of image paths.
        """
        self.beginResetModel()
        self._items = [GalleryEntry(p) for p in paths]
        self.endResetModel()

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        if parent.isValid():
            return 0
        return len(self._items)

    def data(self, index: QModelIndex, role: int = int(Qt.ItemDataRole.DisplayRole)) -> Any:  # noqa: ANN401
        if not index.isValid():
            return None
        item = self._items[index.row()]
        if role == int(Qt.ItemDataRole.DisplayRole):
            return item.path.name
        if role == int(Roles.PATH):
            return str(item.path)
        if role == int(Roles.THUMB):
            return item.thumb
        return None

    def set_thumb(self, row: int, img: QImage) -> None:
        """Set cached thumbnail and notify view."""
        if 0 <= row < len(self._items):
            self._items[row].thumb = img
            idx = self.index(row)
            self.dataChanged.emit(idx, idx, [int(Roles.THUMB)])
