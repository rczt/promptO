from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import QRect, QSize, Qt
from PyQt6.QtGui import QBrush, QColor, QFontMetrics, QImage, QPainter, QPen
from PyQt6.QtWidgets import QStyleOptionViewItem, QStyledItemDelegate
from PyQt6.QtWidgets import QStyle

from .gallery_model import Roles


class ThumbnailDelegate(QStyledItemDelegate):
    """Renders grid thumbnails efficiently (delegate painting)."""

    def __init__(self, thumb_size: int = 160, padding: int = 8) -> None:
        super().__init__()
        self._thumb_size = thumb_size
        self._padding = padding

    def set_thumb_size(self, size: int) -> None:
        self._thumb_size = max(64, min(512, int(size)))

    def sizeHint(self, option: QStyleOptionViewItem, index) -> QSize:  # noqa: N802, ANN001
        # Item: thumbnail + filename line(s)
        h = self._thumb_size + 2 * self._padding + 34
        w = self._thumb_size + 2 * self._padding
        return QSize(w, h)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:  # noqa: ANN001
        painter.save()

        rect = option.rect
        is_selected = bool(option.state & QStyle.StateFlag.State_Selected)
        is_hover = bool(option.state & QStyle.StateFlag.State_MouseOver)

        # background
        if is_selected:
            painter.fillRect(rect, option.palette.highlight())
        elif is_hover:
            painter.fillRect(rect, option.palette.alternateBase())

        # content rect
        pad = self._padding
        thumb_rect = QRect(rect.left() + pad, rect.top() + pad, self._thumb_size, self._thumb_size)
        text_rect = QRect(rect.left() + pad, rect.top() + pad + self._thumb_size + 6, self._thumb_size, rect.height() - (pad + self._thumb_size + 6))

        # thumb
        # thumb: Optional[QImage] = index.data(int(Roles.THUMB))
        # if thumb is not None and not thumb.isNull():
        #     painter.drawImage(thumb_rect, thumb)
        # else:
        #     painter.fillRect(thumb_rect, option.palette.midlight())
        thumb: Optional[QImage] = index.data(int(Roles.THUMB))
        if thumb is not None and not thumb.isNull():
            iw = thumb.width()
            ih = thumb.height()
            tw = thumb_rect.width()
            th = thumb_rect.height()

            # scale-to-fit en conservant le ratio (contain)
            scale = min(tw / iw, th / ih)
            nw = max(1, int(iw * scale))
            nh = max(1, int(ih * scale))

            # centrer dans le carré
            x = thumb_rect.left() + (tw - nw) // 2
            y = thumb_rect.top() + (th - nh) // 2
            target = QRect(x, y, nw, nh)

            painter.drawImage(target, thumb)
        else:
            painter.fillRect(thumb_rect, option.palette.midlight())    

        # frame
        pen = QPen(option.palette.mid().color())
        painter.setPen(pen)
        painter.drawRect(thumb_rect.adjusted(0, 0, -1, -1))

        # text
        painter.setPen(option.palette.text().color() if not is_selected else option.palette.highlightedText().color())
        name = str(index.data(int(Qt.ItemDataRole.DisplayRole)) or "")
        fm = QFontMetrics(painter.font())
        elided = fm.elidedText(name, Qt.TextElideMode.ElideMiddle, text_rect.width())
        painter.drawText(text_rect, int(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft), elided)

        painter.restore()
