from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

from PyQt6.QtCore import QObject, QRunnable, Qt, QThreadPool, pyqtSignal
from PyQt6.QtGui import QImage


class ThumbResult(QObject):
    """Signals for thumbnail loading."""
    loaded = pyqtSignal(int, QImage)


class ThumbTask(QRunnable):
    """Background task to load and scale thumbnails."""

    def __init__(self, row: int, path: Path, size: int, signals: ThumbResult) -> None:
        super().__init__()
        self._row = row
        self._path = path
        self._size = size
        self._signals = signals

    def run(self) -> None:
        img = QImage(str(self._path))
        if img.isNull():
            return
        scaled = img.scaled(self._size, self._size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self._signals.loaded.emit(self._row, scaled)


class ThumbnailLoader(QObject):
    """Manages asynchronous thumbnail loading with a thread pool."""

    def __init__(self, pool: Optional[QThreadPool] = None) -> None:
        super().__init__()
        self._pool = pool or QThreadPool.globalInstance()
        self.signals = ThumbResult()

    def request(self, row: int, path: Path, size: int) -> None:
        """Queue a thumbnail load request."""
        task = ThumbTask(row=row, path=path, size=size, signals=self.signals)
        self._pool.start(task)
