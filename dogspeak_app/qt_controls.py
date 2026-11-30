"""Small drawn controls for the Qt window: one chevron and one microphone everywhere.

Qt's stylesheet arrows look different on each control and sit in odd places, so
the arrows here are painted by hand, centred, in the text colour.
"""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QComboBox, QLabel, QLineEdit, QListView, QMenu, QSizePolicy, QStyle, QStyleOptionComboBox, QStylePainter,
    QToolButton)

from . import paths
from . import qt_design as d

APP_ID = 'io.github.Remco28.Dogspeak'


def _colour(widget, muted=False):
    p = d.palette(d.is_dark())
    if not widget.isEnabled():
        return p['muted']
    return p['muted'] if muted else p['ink']


def paint_chevron(painter, centre, colour, size=d.CHEVRON):
    """A downward chevron, size pixels wide, centred on centre."""
    half = size / 2
    path = QPainterPath(QPointF(centre.x() - half, centre.y() - half / 2))
    path.lineTo(centre.x(), centre.y() + half / 2)
    path.lineTo(centre.x() + half, centre.y() - half / 2)
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QPen(QColor(colour), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter.setBrush(Qt.NoBrush)
    painter.drawPath(path)
    painter.restore()


def paint_microphone(painter, centre, colour):
    """A microphone glyph about ICON pixels tall, centred on centre."""
    x, y = centre.x(), centre.y()
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QPen(QColor(colour), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter.setBrush(Qt.NoBrush)
    painter.drawRoundedRect(QRectF(x - 3, y - 8, 6, 10), 3, 3)          # capsule
    painter.drawArc(QRectF(x - 6, y - 4, 12, 9), 180 * 16, 180 * 16)   # cradle
    painter.drawLine(QPointF(x, y + 5), QPointF(x, y + 8))             # stand
    painter.drawLine(QPointF(x - 3.5, y + 8), QPointF(x + 3.5, y + 8))  # base
    painter.restore()


class ChevronCombo(QComboBox):
    """A combo box with the shared chevron; with microphone=True, a microphone on the left."""

    def __init__(self, microphone=False, parent=None):
        super().__init__(parent)
        self.microphone = microphone
        self.compact = False
        self.setProperty('chevron', True)
        self.setView(QListView())  # without it Qt ignores the stylesheet's row padding
        if microphone:
            self.setProperty('leadingIcon', True)

    def set_compact(self, compact):
        """Only the glyph and the chevron; the tooltip names the choice."""
        if compact != self.compact:
            self.compact = compact
            self.update()

    def paintEvent(self, event):
        # The box and its text, the text ending in … when it does not fit.
        painter = QStylePainter(self)
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        field = self.style().subControlRect(QStyle.CC_ComboBox, option,
                                            QStyle.SC_ComboBoxEditField, self)
        option.currentText = '' if self.compact else self.fontMetrics().elidedText(
            option.currentText, Qt.ElideRight, max(0, field.width()))
        painter.drawComplexControl(QStyle.CC_ComboBox, option)
        painter.drawControl(QStyle.CE_ComboBoxLabel, option)
        painter.end()
        painter = QPainter(self)
        rect = self.rect()
        paint_chevron(painter, QPointF(rect.right() - d.SPACE_M - 1, rect.center().y() + 0.5),
                      _colour(self))
        if self.microphone:
            paint_microphone(painter, QPointF(d.SPACE_M + 3, rect.center().y()),
                             _colour(self, muted=True))
        painter.end()


class ChevronButton(QToolButton):
    """A button that opens a menu: its text (if any), then the shared chevron."""

    def __init__(self, text='', parent=None):
        super().__init__(parent)
        self.setText(text)
        self.setProperty('chevron', True)
        self.setPopupMode(QToolButton.InstantPopup)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        rect = self.rect()
        x = rect.center().x() if not self.text() else rect.right() - d.SPACE_M - 1
        paint_chevron(painter, QPointF(x, rect.center().y() + 0.5), _colour(self))
        painter.end()


class ElidedLabel(QLabel):
    """One line of text that ends in … instead of widening its parent."""

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.full = text
        self.setTextFormat(Qt.PlainText)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.setToolTip(text if len(text) > 40 else '')

    def set_full(self, text):
        self.full = text
        self.setToolTip(text if len(text) > 40 else '')
        self._elide()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._elide()

    def _elide(self):
        shown = self.fontMetrics().elidedText(self.full, Qt.ElideRight, max(0, self.width()))
        if shown != self.text():
            self.setText(shown)


class RightAlignedMenu(QMenu):
    """A menu whose right edge lines up with its button's, so it opens into the window."""
    anchor = None

    def showEvent(self, event):
        super().showEvent(event)
        if self.anchor is not None:
            right = self.anchor.mapToGlobal(self.anchor.rect().bottomRight())
            self.move(right.x() - self.width() + 1, self.y())


def paint_pencil(painter, centre, colour):
    """A small pencil, the mark for "you can type here"."""
    x, y = centre.x(), centre.y()
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QPen(QColor(colour), 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter.drawLine(QPointF(x - 4.5, y + 4.5), QPointF(x + 3, y - 3))      # body
    painter.drawLine(QPointF(x + 1.5, y - 4.5), QPointF(x + 4.5, y - 1.5))  # end
    painter.drawLine(QPointF(x - 4.5, y + 4.5), QPointF(x - 3.5, y + 1.5))  # tip
    painter.restore()


class TitleField(QLineEdit):
    """The draft's title: a pencil says it can be edited, and the first click selects it
    all, so typing renames."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._select_on_click = False
        self.pencil = True

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.pencil = self.width() >= 160  # a narrow box keeps its room for the title
        self.setTextMargins(0, 0, d.ICON + d.SPACE_XS if self.pencil else 0, 0)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        if event.reason() == Qt.MouseFocusReason:
            self._select_on_click = True

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self._select_on_click and not self.hasSelectedText():
            self.selectAll()
        self._select_on_click = False

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.hasFocus() or not self.pencil:
            return
        painter = QPainter(self)
        rect = self.rect()
        paint_pencil(painter, QPointF(rect.right() - d.SPACE_M - 2, rect.center().y()),
                     _colour(self, muted=True))
        painter.end()


def logo_pixmap(size):
    path = paths.ROOT / 'data' / 'icons' / 'hicolor' / '256x256' / 'apps' / f'{APP_ID}.png'
    if not path.exists():
        path = path.parents[2] / '128x128' / 'apps' / f'{APP_ID}.png'
    pix = QPixmap(str(path))
    if pix.isNull():
        return pix
    return pix.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
