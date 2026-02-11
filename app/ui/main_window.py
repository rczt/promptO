from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from PyQt6.QtCore import QDir, QSize, Qt, QSettings

from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListView,
    QMainWindow,
    QMessageBox,
    QSlider,
    QSplitter,
    QToolBar,
    QWidget,
)

from app.ui.controllers.app_controller import AppController
from app.ui.widgets.gallery_model import GalleryModel, Roles
from app.ui.widgets.prompt_panel import PromptPanel
from app.ui.widgets.thumbnail_delegate import ThumbnailDelegate
from app.ui.widgets.thumbnail_loader import ThumbnailLoader


def _collect_images(folder: Path) -> List[Path]:
    exts = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
    out: List[Path] = []
    for p in folder.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts:
            out.append(p)
    out.sort()
    return out


class MainWindow(QMainWindow):
    """Prompt Management Tool main window."""

    def __init__(self) -> None:
        super().__init__()
        # ---------------------------
        self._settings = QSettings("RMI", "PromptManagerTool")
        self._last_folder: Path | None = None
        # ---------------------------
        
        self.setWindowTitle("Prompt Management Tool (PyQt6)")
        self.resize(1400, 900)

        self._model = GalleryModel()
        self._delegate = ThumbnailDelegate(thumb_size=160)
        self._thumb_loader = ThumbnailLoader()
        self._thumb_loader.signals.loaded.connect(self._on_thumb_loaded)

        self._view = QListView()
        self._view.setModel(self._model)
        self._view.setItemDelegate(self._delegate)
        self._view.setViewMode(QListView.ViewMode.IconMode)
        self._view.setResizeMode(QListView.ResizeMode.Adjust)
        self._view.setUniformItemSizes(False)
        self._view.setSpacing(10)
        self._view.setSelectionMode(QListView.SelectionMode.SingleSelection)
        self._view.setWrapping(True)
        self._view.setWordWrap(True)
        self._view.setMouseTracking(True)

        self._panel = PromptPanel()
        self._controller = AppController(self._panel, parent=self)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._view)
        splitter.addWidget(self._panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)

        self.setCentralWidget(splitter)

        self._build_toolbar()
        self._connect()
        
        # maintenant seulement, on peut charger un dossier
        self._restore_last_folder()


    def _build_toolbar(self) -> None:
        tb = QToolBar("Main")
        tb.setIconSize(QSize(16, 16))
        self.addToolBar(tb)

        open_btn = tb.addAction("Open Folder…")
        open_btn.triggered.connect(self.open_folder)

        tb.addSeparator()
        tb.addWidget(QLabel("Thumbnail size"))
        self._size_slider = QSlider(Qt.Orientation.Horizontal)
        self._size_slider.setRange(96, 320)
        self._size_slider.setValue(160)
        self._size_slider.setFixedWidth(220)
        tb.addWidget(self._size_slider)

    def _connect(self) -> None:
        self._size_slider.valueChanged.connect(self._on_size_changed)
        self._view.selectionModel().currentChanged.connect(self._on_current_changed)
        self._view.viewportEntered.connect(self._queue_visible_thumbs)
        self._view.verticalScrollBar().valueChanged.connect(lambda _: self._queue_visible_thumbs())
        self._view.horizontalScrollBar().valueChanged.connect(lambda _: self._queue_visible_thumbs())

    def open_folder(self) -> None:
        """Open a folder and populate the gallery."""
        # folder = QFileDialog.getExistingDirectory(self, "Select image folder", QDir.homePath())
        # if not folder:
        #     return
        # fpath = Path(folder)
        # paths = _collect_images(fpath)
        # if not paths:
        #     QMessageBox.information(self, "No images", "No images found in this folder.")
        #     return

        # self._model.set_items(paths)
        # self._view.scrollToTop()
        # self._controller.select_path(None)
        # self._queue_visible_thumbs()
        start_dir = str(self._last_folder) if self._last_folder else QDir.homePath()
        folder = QFileDialog.getExistingDirectory(self, "Select image folder", start_dir)
        if not folder:
            return

        fpath = Path(folder)
        self._save_last_folder(fpath)
        self._load_folder(fpath)

    def _on_size_changed(self, v: int) -> None:
        self._delegate.set_thumb_size(v)
        self._view.doItemsLayout()
        self._queue_visible_thumbs()

    def _on_current_changed(self, current, previous) -> None:  # noqa: ANN001
        if not current.isValid():
            self._controller.select_path(None)
            return
        path_str = current.data(int(Roles.PATH))
        path = Path(path_str)
        self._controller.select_path(path)

    def _queue_visible_thumbs(self) -> None:
        """Queue thumbnail loading for items likely visible."""
        count = self._model.rowCount()
        if count <= 0:
            return

        viewport = self._view.viewport().rect()
        top_left = self._view.indexAt(viewport.topLeft())

        # IMPORTANT: si indexAt échoue, on charge un chunk de tête (robuste)
        if not top_left.isValid():
            start = 0
            end = min(count - 1, 300)
        else:
            start = max(0, top_left.row() - 30)
            end = min(count - 1, top_left.row() + 300)

        size = self._size_slider.value()

        for row in range(start, end + 1):
            idx = self._model.index(row)
            thumb = idx.data(int(Roles.THUMB))
            if thumb is None:
                p = Path(str(idx.data(int(Roles.PATH))))
                self._thumb_loader.request(row=row, path=p, size=size)

    def _on_thumb_loaded(self, row: int, img) -> None:  # noqa: ANN001
        self._model.set_thumb(row, img)

    def _restore_last_folder(self) -> None:
        """Restore and auto-open last folder if available."""
        v = self._settings.value("last_folder", "", type=str)
        if not v:
            return
        p = Path(v)
        if p.exists() and p.is_dir():
            self._last_folder = p
            self._load_folder(p)

    def _save_last_folder(self, folder: Path) -> None:
        """Persist last folder path."""
        self._last_folder = folder
        self._settings.setValue("last_folder", str(folder))

    def _load_folder(self, folder: Path) -> None:
        """Load images from folder into the gallery."""
        paths = _collect_images(folder)
        if not paths:
            QMessageBox.information(self, "No images", "No images found in this folder.")
            return

        self._model.set_items(paths)
        self._view.scrollToTop()
        self._controller.select_path(None)
        self._queue_visible_thumbs()

