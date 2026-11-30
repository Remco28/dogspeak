"""Dogspeak's window on Windows, in Qt. Run from the project environment:

    .venv\\Scripts\\pythonw.exe -m dogspeak_app.qt_app [--toggle-recording] [--import-audio FILE]

Field Recorder + ON AIR Focused Instrument layout: slim header with the
puppy-at-the-microphone mark, eye-level Hero Instrument Strip with a 1:55
tape meter, centered draft sheet, and a bottom Instrument Dock that wraps
cleanly down to 440 px wide.
"""
import argparse
import getpass
import json
import logging
import logging.handlers
import os
import signal
import sys
import time
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (
    QAction, QColor, QGuiApplication, QIcon, QKeySequence, QPainter,
    QTextCursor, QTextDocument)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFileDialog, QFrame, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QMainWindow, QMenu, QMessageBox, QPlainTextDocumentLayout,
    QPushButton, QSizePolicy, QSystemTrayIcon, QToolButton, QVBoxLayout, QWidget)

from . import hotkeys, paths
from . import qt_design as d
from .controller import Controller, background
from .qt_cleanup import PANEL_HINT, PANEL_HINT_SWAPPED, CleanupView, SettingsDialog
from .qt_controls import ChevronButton, ChevronCombo, ElidedLabel, RightAlignedMenu, TitleField
from .qt_editor import DraftEditor, to_qt
from .qt_overlay import Pill
from .ui_values import (
    FEEDBACK_SECONDS,
    MAX_RECORDING_LABEL,
    MAX_RECORDING_SECONDS,
    NEAR_CAP_SECONDS,
    format_cap_readout,
    format_duration,
)

APP_ID = 'io.github.Remco28.Dogspeak'
APP_MUTEX = 'io.github.Remco28.Dogspeak.Running'
log = logging.getLogger('dogspeak')
IN_WINDOW_SHORTCUT = 'Ctrl+Shift+R'
UNTITLED = 'Untitled'  # a new draft's stored title; shown as the field's placeholder
AUDIO_FILTER = 'Audio files (*.wav *.flac *.ogg *.mp3);;All files (*)'


def app_icon():
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addFile(str(paths.ROOT / 'data' / 'icons' / 'hicolor' / f'{size}x{size}' / 'apps'
                         / f'{APP_ID}.png'))
    return icon


def _repolish(widget):
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)


class TapeMeter(QWidget):
    """6 px ruled hardware progress rail for 1:55 recording cap & busy states."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(d.METER_HEIGHT)
        self.mode = 'hidden'
        self.fraction = 0.0
        self.phase = 0.0  # always takes its space, so the strip never changes height

    def set_state(self, mode, fraction=None, phase=0.0):
        self.mode = mode
        if fraction is not None:
            self.fraction = max(0.0, min(1.0, float(fraction)))
        self.phase = phase % 1.0
        self.update()

    def paintEvent(self, _event):
        if self.mode == 'hidden':
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        pal = d.palette(d.is_dark(self))
        w, h = float(self.width()), float(self.height())
        if w <= 0 or h <= 0:
            return
        track = QColor(pal['ink'])
        track.setAlpha(30)
        painter.setPen(Qt.NoPen)
        painter.setBrush(track)
        painter.drawRoundedRect(QRectF(0, 0, w, h), 2.5, 2.5)

        colour_key = {
            'recording': 'accent',
            'nearcap': 'warn',
            'loading': 'warn',
            'transcribing': 'warn',
            'llm': 'ext',
        }.get(self.mode, 'accent')
        fill = QColor(pal[colour_key])
        painter.setBrush(fill)
        if self.mode in ('recording', 'nearcap'):
            fill_w = max(4.0, w * self.fraction) if self.fraction > 0 else 0.0
            if fill_w > 0:
                painter.drawRoundedRect(QRectF(0, 0, fill_w, h), 2.5, 2.5)
        else:
            # Indeterminate stepped bar, no animations — updates on the 200 ms tick.
            seg_w = max(44.0, w * 0.34)
            x = (w + seg_w) * self.phase - seg_w
            painter.setClipRect(QRectF(0, 0, w, h))
            painter.drawRoundedRect(QRectF(x, 0, seg_w, h), 2.5, 2.5)
            painter.setClipping(False)

        # Broadcast scale tick dividers (5 equal segments along the 1:55 track).
        tick = QColor(pal['canvas'])
        tick.setAlpha(185)
        painter.setBrush(tick)
        for i in range(1, 5):
            tx = w * (i / 5.0)
            painter.drawRect(QRectF(tx - 1.0, 0, 2.0, h))


class Dispatcher(QObject):
    """dispatch(fn, *args): run fn on the UI thread, from any thread."""

    call = Signal(object)

    def __init__(self):
        super().__init__()
        self.call.connect(self._run, Qt.QueuedConnection)

    def _run(self, item):
        fn, args = item
        fn(*args)

    def __call__(self, fn, *args):
        self.call.emit((fn, args))


WM_DEVICECHANGE = 0x0219
DEVICE_EVENTS = {0x0007, 0x8000, 0x8004}  # DBT_DEVNODES_CHANGED, DEVICEARRIVAL, REMOVECOMPLETE


def _is_windows_message(event_type):
    """nativeEvent's type comes as a QByteArray; compare its bytes."""
    data = event_type.data() if hasattr(event_type, 'data') else event_type
    return bytes(data) == b'windows_generic_MSG'


def _is_device_change(message):
    """True if a Windows message (a pointer to MSG) says devices were added or removed."""
    try:
        from ctypes import wintypes
        msg = wintypes.MSG.from_address(int(message))
        return msg.message == WM_DEVICECHANGE and msg.wParam in DEVICE_EVENTS
    except Exception:
        return False


ASK_DELETE = 'Delete this draft for good?'


class DraftsDialog(QDialog):
    """The Drafts drop-down: a list that opens under the Drafts button (or under ☰ when
    Drafts lives there) and closes when you pick a draft, press Escape or click away.
    Delete asks inside its own row, since a separate box would close the list."""

    def __init__(self, window, anchor=None):
        super().__init__(window, Qt.Popup)
        self.main = window  # an attribute called window would hide QWidget.window()
        self.anchor = anchor
        self.setObjectName('draftsPopup')
        self.setAccessibleName('Drafts')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(d.SPACE_XS, d.SPACE_XS, d.SPACE_XS, d.SPACE_XS)
        self.rows = QListWidget()
        self.rows.setObjectName('draftsList')
        self.rows.setAccessibleName('Drafts')
        self.rows.setFrameShape(QFrame.NoFrame)
        self.rows.setSpacing(1)
        self.rows.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.rows.itemActivated.connect(self._open)
        self.rows.itemClicked.connect(self._open)
        layout.addWidget(self.rows)
        drafts = window.controller.store.list_drafts()
        # Empty drafts go last, so the first row is real writing.
        for draft in sorted(drafts, key=lambda dr: not dr.content.strip()):
            self._add(draft)
        self.rows.setCurrentRow(0)
        self.rows.installEventFilter(self)
        self._place()

    def _add(self, draft):
        item = QListWidgetItem(self.rows)
        item.setData(Qt.UserRole, draft.id)
        name = draft.title or 'Untitled'
        row = QWidget()
        line = QHBoxLayout(row)
        line.setContentsMargins(d.SPACE_S, d.SPACE_XS + 2, d.SPACE_XS, d.SPACE_XS + 2)
        text = QVBoxLayout()
        text.setSpacing(2)
        title = ElidedLabel(name)
        bold = title.font()
        bold.setBold(True)
        title.setFont(bold)
        preview = ElidedLabel(' '.join(draft.content.split())[:300] or 'Empty draft')
        preview.setProperty('muted', True)
        text.addWidget(title)
        text.addWidget(preview)
        line.addLayout(text, 1)
        if draft.id == self.main.displayed_draft:
            here = QLabel('Open')
            here.setProperty('muted', True)
            here.setToolTip('The draft in the window now')
            line.addWidget(here)
        delete = QToolButton()
        delete.setText('Delete')
        delete.setToolTip('Delete draft')
        delete.setAccessibleName(f'Delete {name}')
        delete.setCursor(Qt.PointingHandCursor)
        keep = QToolButton()
        keep.setText('Keep')
        keep.setAccessibleName(f'Keep {name}')
        keep.setCursor(Qt.PointingHandCursor)
        sure = QToolButton()
        sure.setObjectName('dangerBtn')
        sure.setText('Delete')
        sure.setToolTip('Delete this draft and its saved transcripts')
        sure.setAccessibleName(f'Yes, delete {name}')
        sure.setCursor(Qt.PointingHandCursor)
        for button in (keep, sure):
            button.hide()
            line.addWidget(button)
        line.addWidget(delete)
        row.parts, row.preview = (preview, delete, keep, sure), preview.full
        delete.clicked.connect(lambda _=False, it=item: self.ask(it))
        keep.clicked.connect(lambda _=False, it=item: self.ask(it, False))
        sure.clicked.connect(lambda _=False, it=item: self._delete(it))
        item.setSizeHint(QSize(0, row.sizeHint().height()))
        self.rows.setItemWidget(item, row)

    def _place(self):
        """Open under the anchor, inside the window, as tall as the list (up to a limit)."""
        main = self.main
        width = min(440, max(300, main.width() - 2 * d.SPACE_M))
        rows = sum(self.rows.sizeHintForRow(i) + 2 for i in range(self.rows.count()))
        anchor = self.anchor if self.anchor is not None and self.anchor.isVisible() else None
        if anchor is not None:
            below = anchor.mapToGlobal(anchor.rect().bottomLeft())
            x, y = below.x(), below.y() + 2
            if anchor is main.menu_button:  # ☰ sits at the right: open leftwards
                x = anchor.mapToGlobal(anchor.rect().bottomRight()).x() - width + 1
        else:
            x = main.mapToGlobal(main.rect().topLeft()).x() + (main.width() - width) // 2
            y = main.mapToGlobal(main.rect().topLeft()).y() + d.SPACE_XL
        left = main.mapToGlobal(main.rect().topLeft()).x() + d.SPACE_XS
        right = main.mapToGlobal(main.rect().topRight()).x() - d.SPACE_XS
        x = max(left, min(x, right - width))
        room = main.mapToGlobal(main.rect().bottomLeft()).y() - y - d.SPACE_M
        height = max(160, min(rows + 2 * d.SPACE_XS + 4, 440, room))
        self.setGeometry(x, y, width, height)

    def ask(self, item, asking=True):
        """Turn a row into its own "Delete this?" question, or back."""
        row = self.rows.itemWidget(item)
        preview, delete, keep, sure = row.parts
        preview.set_full(ASK_DELETE if asking else row.preview)
        preview.setProperty('muted', not asking)
        preview.setProperty('error', asking)
        preview.style().unpolish(preview)
        preview.style().polish(preview)
        delete.setVisible(not asking)
        keep.setVisible(asking)
        sure.setVisible(asking)
        self.rows.setCurrentItem(item)
        (keep if asking else self.rows).setFocus()

    def _asking(self):
        for i in range(self.rows.count()):
            item = self.rows.item(i)
            if self.rows.itemWidget(item).parts[3].isVisible():
                return item
        return None

    def _delete(self, item):
        if self.main.delete_draft(item.data(Qt.UserRole)):
            self.rows.takeItem(self.rows.row(item))
            self.rows.setFocus()
            if not self.rows.count():
                self.reject()

    def eventFilter(self, watched, event):
        if (watched is self.rows and event.type() == QEvent.Resize
                and event.size().width() != event.oldSize().width()):
            # A list keeps the row width of its first layout, even after it narrows (Qt
            # only redoes it for a height change). On Windows that first layout can come
            # before the list is narrowed to fit, which left Delete past the right edge
            # (Frank, at 200% scaling). So lay the rows out again for the new width.
            QTimer.singleShot(0, self.rows.doItemsLayout)
        if (watched is self.rows and event.type() == QEvent.KeyPress
                and event.key() == Qt.Key_Delete and self.rows.currentItem() is not None):
            self.ask(self.rows.currentItem())
            return True
        return super().eventFilter(watched, event)

    def keyPressEvent(self, event):
        asking = self._asking()
        if event.key() == Qt.Key_Escape and asking is not None:
            self.ask(asking, False)  # Escape backs out of the question first
            return
        super().keyPressEvent(event)

    def mousePressEvent(self, event):
        # A click on the button that opened the list closes it, instead of reopening it.
        anchor, at = self.anchor, event.globalPosition().toPoint()
        if (anchor is not None and not self.rect().contains(event.position().toPoint())
                and anchor.rect().contains(anchor.mapFromGlobal(at))):
            self.setAttribute(Qt.WA_NoMouseReplay)
        super().mousePressEvent(event)

    def _open(self, item):
        draft_id = item.data(Qt.UserRole)
        self.main.perform(lambda: self.main.open_draft(draft_id))
        self.accept()
        self.main.editor.setFocus()


class ScratchpadWindow(QMainWindow):
    def __init__(self, controller, sources_provider, cleanup, hotkeys_factory=None, tray=True,
                 sources_watcher=None):
        super().__init__()
        self.controller, self.cleanup = controller, cleanup
        self.setWindowTitle('Dogspeak')
        self.setWindowIcon(app_icon())
        self.setMinimumWidth(d.MIN_WINDOW_WIDTH)
        self.resize(d.DEFAULT_WINDOW_WIDTH, d.DEFAULT_WINDOW_HEIGHT)
        self.rendering = self.closing = False
        self._narrow = None
        self._stage_width = d.DEFAULT_WINDOW_WIDTH
        self._job_seen = False
        self._dark_theme = d.is_dark(QApplication.instance())
        self._updating_theme = False
        self.last_edit, self.typing_pause = float('-inf'), 1.0
        self.documents = {}
        self.displayed_draft = None
        self.drafts_dialog = self.settings_dialog = None
        self._tray_hint_shown = False
        self.notice_timer = QTimer(self, singleShot=True, interval=FEEDBACK_SECONDS * 1000)
        self.save_timer = QTimer(self, singleShot=True, interval=500)
        self.save_timer.timeout.connect(self._autosave)

        self.editor = DraftEditor()
        self.editor.setTabChangesFocus(True)  # Ctrl+Tab types a tab (DraftEditor)
        self.cleanup_view = CleanupView(self, cleanup)
        self._build_actions()

        central = QWidget()
        central.setObjectName('central')
        column = QVBoxLayout(central)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        column.addWidget(self._build_header())

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.stage = stage = QWidget()
        stage.setObjectName('editorStage')
        self.panel_swapped = False  # narrow window: the suggestions shown in place of the draft
        stage_col = QVBoxLayout(stage)
        stage_col.setContentsMargins(0, 0, 0, 0)
        stage_col.setSpacing(0)
        stage_col.addWidget(self._build_hero_strip())
        stage_col.addWidget(self._centred(self.cleanup_view.banner))
        stage_col.addWidget(self.editor, 1)
        stage_col.addWidget(self._centred(self._build_notice()))
        stage_col.addWidget(self._build_dock())

        body.addWidget(stage, 1)
        body.addWidget(self.cleanup_view.panel)
        column.addLayout(body, 1)
        self.setCentralWidget(central)

        self.editor.undoAvailable.connect(lambda _a: self._update_clear_actions())
        self.editor.redoAvailable.connect(lambda _a: self._update_clear_actions())
        self.editor.setContextMenuPolicy(Qt.CustomContextMenu)
        self.editor.customContextMenuRequested.connect(self._editor_menu)

        c = controller
        c.on_draft = self.render_draft
        c.on_status = self._status_changed
        self._logged_status = None
        c.insertion_point = self._insertion_point
        c.hold_result = self._hold_result
        c.focused = lambda: self.isVisible() and self.isActiveWindow()
        c.on_transcript = self._copy_transcript
        QApplication.instance().installEventFilter(self)
        QApplication.instance().focusChanged.connect(self._focus_fell)

        self.pill = Pill()
        self._pill_shown = self._pill_keys = None
        self._pill_state = ''
        self._copied = self._announce_ready = False
        self.pill_timer = QTimer(self, singleShot=True)
        self.pill_timer.timeout.connect(self._hide_overlay)
        self.tray = self._build_tray() if tray and QSystemTrayIcon.isSystemTrayAvailable() else None
        self.hotkeys = (hotkeys_factory or (lambda _w: hotkeys.NoHotkeys()))(self)
        self.shortcut_problem = self._register_shortcut(
            c.store.get_setting('hotkey', hotkeys.DEFAULT) or hotkeys.DEFAULT)
        if self.shortcut_problem:
            log.warning('shortcut: %s', self.shortcut_problem)

        self._apply_responsive_layout(self.width())
        self._set_tab_order()
        self.render_draft(c.draft)
        self.cleanup_view.refresh()
        self.tick_timer = QTimer(self, interval=200)
        self.tick_timer.timeout.connect(c.tick)
        self.tick_timer.start()

        # Microphones come and go: list them now, and again when they change.
        self._sources_provider = sources_provider
        self._listing = self._list_again = False
        self._listed_at = None
        self.device_timer = QTimer(self, singleShot=True, interval=1500)  # let a device settle
        self.device_timer.timeout.connect(self.refresh_sources)
        self._stop_watching = (sources_watcher(lambda: c.dispatch(self.device_timer.start))
                               if sources_watcher else None)
        self.refresh_sources()

    def _focus_fell(self, old, new):
        """One rule for the keyboard: when the control that has it greys out or hides,
        Qt hands it to the next control in line, often the title, where the next key
        would do damage. Send it to the draft instead (or, when the Suggestions panel
        has replaced the draft, to the Suggestions button)."""
        if old is None or self.closing:
            return
        try:
            if old.window() is not self or (new is not None and new.window() is not self):
                return
            fell = not old.isEnabled() or old.isHidden() or not old.isVisibleTo(self)
        except RuntimeError:  # the control itself was deleted
            fell = True
        if not fell or new is self.editor:
            return

        def land():
            (self.editor if not self.stage.isHidden() else self.cleanup_view.panel_button).setFocus()
        QTimer.singleShot(0, land)  # after the layout has settled (a swap may still be under way)

    # Building
    @staticmethod
    def _centred(card):
        """Full width up to the strip's width, centred like the strip and the dock.
        Hidden card, no height: the wrapper has no margins of its own."""
        card.setMaximumWidth(d.EDITOR_MAX_WIDTH + 60 + 2 * d.SPACE_M)
        wrap = QWidget()
        row = QHBoxLayout(wrap)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        row.addStretch(1)
        row.addWidget(card, 10000)
        row.addStretch(1)
        return wrap

    def _set_tab_order(self):
        """Top to bottom, left to right: header, draft, dock, then the panel."""
        view = self.cleanup_view
        chain = [self.title_entry, self.new_button, self.open_button, self.microphone,
                 view.panel_button, self.menu_button, view.banner_button, self.editor,
                 self.notice_button, self.record_button,
                 self.copy_clear_button, self.copy_all_button, view.purpose, view.purpose_menu,
                 view.clean_button, view.revert_button, view.version_menu, view.hide_button]
        for first, second in zip(chain, chain[1:]):
            QWidget.setTabOrder(first, second)

    def _build_actions(self):
        self.actions_by_name = {}
        for name, text, slot, keys in [
            ('new-draft', 'New draft', self.new_draft, 'Ctrl+N'),
            ('open-draft', 'Open a draft…', self.show_drafts, 'Ctrl+O'),
            ('copy-all', 'Copy all', self.copy_all_and_say, 'Ctrl+Shift+C'),
            ('copy-clear', 'Copy && Clear', self.copy_and_clear, 'Ctrl+Shift+X'),
            ('clear', 'Clear', self.clear_text, None),
            ('delete-draft', 'Delete this draft…', self.ask_delete_open_draft, None),
            ('toggle-recording', 'Record', self.toggle_recording, IN_WINDOW_SHORTCUT),
            ('clean-up', 'Clean up', lambda: self.cleanup.start(), 'Ctrl+Shift+L'),
            ('settings', 'Settings…', self.show_settings, 'Ctrl+,'),
            ('undo', 'Undo', lambda: self.editor.isReadOnly() or self.editor.undo(), 'Ctrl+Z'),
            ('redo', 'Redo', lambda: self.editor.isReadOnly() or self.editor.redo(), 'Ctrl+Y'),
            ('move-line-up', 'Move line up', lambda: self.editor.move_lines(False), 'Alt+Up'),
            ('move-line-down', 'Move line down', lambda: self.editor.move_lines(True), 'Alt+Down'),
            ('import-audio', 'Import audio file…', self.import_audio_dialog, None),
            ('quit', 'Quit', self.quit_session, 'Ctrl+Q'),
        ]:
            action = QAction(text, self)
            if keys:
                action.setShortcut(QKeySequence(keys))
            action.triggered.connect(lambda _=False, slot=slot: self.perform(slot))
            self.addAction(action)
            self.actions_by_name[name] = action
        for name in ('move-line-up', 'move-line-down'):
            # Alt+Up and Alt+Down belong to the draft; elsewhere they open lists.
            action = self.actions_by_name[name]
            self.removeAction(action)
            action.setShortcutContext(Qt.WidgetShortcut)
            self.editor.addAction(action)

    def _tool(self, text, tooltip, action=None, slot=None, flat=False):
        button = QToolButton()
        if flat:
            button.setObjectName('flatBtn')
        button.setText(text)
        button.setToolTip(tooltip)
        button.setAccessibleName(text.replace('&&', 'and'))
        button.setCursor(Qt.PointingHandCursor)
        button.setToolButtonStyle(Qt.ToolButtonTextOnly)
        button.clicked.connect(slot or (lambda: self.actions_by_name[action].trigger()))
        return button

    def _build_header(self):
        header = QFrame()
        header.setObjectName('headerBar')
        row = QHBoxLayout(header)
        row.setContentsMargins(d.SPACE_M, d.SPACE_S, d.SPACE_M, d.SPACE_S)
        row.setSpacing(d.SPACE_S)

        self.title_entry = TitleField()
        self.title_entry.setObjectName('titleEntry')
        self.title_entry.setPlaceholderText('Draft title')
        self.title_entry.setToolTip('Draft title')
        self.title_entry.setAccessibleName('Draft title')
        self.title_entry.setMinimumWidth(90)
        self.title_entry.setMaximumWidth(280)
        self.title_entry.textEdited.connect(lambda _t: self._changed(title=True))
        self.title_entry.returnPressed.connect(
            lambda: self.stage.isHidden() or self.editor.setFocus())
        row.addWidget(self.title_entry, 1)

        self.new_button = self._tool('New', 'New draft (Ctrl+N)', 'new-draft')
        self.open_button = ChevronButton('Drafts')
        self.open_button.setPopupMode(QToolButton.DelayedPopup)  # it opens a list, not a menu
        self.open_button.setToolTip('Your drafts (Ctrl+O)')
        self.open_button.setAccessibleName('Drafts')
        self.open_button.clicked.connect(lambda: self.actions_by_name['open-draft'].trigger())
        row.addWidget(self.new_button)
        row.addWidget(self.open_button)
        row.addStretch(1)

        self.sources = [None]
        self.updating_sources = False
        self.microphone = ChevronCombo(microphone=True)
        self.microphone.addItem('System default')
        self.microphone.setToolTip('Microphone')
        self.microphone.setAccessibleName('Microphone')
        self.microphone.setMinimumWidth(150)
        self.microphone.setMaximumWidth(260)
        self.microphone.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        self.microphone.activated.connect(self._microphone_changed)
        self.microphone.currentIndexChanged.connect(lambda _i: self._show_microphone())
        row.addWidget(self.microphone)

        row.addWidget(self.cleanup_view.panel_button)

        menu = RightAlignedMenu(self)
        for name in ('new-draft', 'open-draft'):
            menu.addAction(self.actions_by_name[name])
        menu.addSeparator()
        for name in ('undo', 'redo'):
            menu.addAction(self.actions_by_name[name])
        menu.addSeparator()
        for name in ('copy-all', 'copy-clear', 'clear', 'delete-draft'):
            menu.addAction(self.actions_by_name[name])
        menu.addSeparator()
        for name in ('move-line-up', 'move-line-down'):
            menu.addAction(self.actions_by_name[name])
        menu.addSeparator()
        menu.addAction(self.actions_by_name['import-audio'])
        menu.addAction(self.actions_by_name['settings'])
        menu.addSeparator()
        menu.addAction(self.actions_by_name['quit'])
        self.menu_button = QToolButton()
        self.menu_button.setText('☰')
        self.menu_button.setObjectName('menu')
        self.menu_button.setToolTip('Main menu')
        self.menu_button.setAccessibleName('Main menu')
        self.menu_button.setCursor(Qt.PointingHandCursor)
        self.menu_button.setPopupMode(QToolButton.InstantPopup)
        self.menu_button.setMenu(menu)
        menu.anchor = self.menu_button
        row.addWidget(self.menu_button)
        return header

    def _build_hero_strip(self):
        """Eye-level ON AIR / Field Recorder status strip directly above the draft."""
        wrap = QWidget()
        wrap.setObjectName('heroWrap')
        outer = QHBoxLayout(wrap)
        outer.setContentsMargins(d.SPACE_M, d.SPACE_M, d.SPACE_M, 0)
        outer.setSpacing(0)

        self.hero_strip = QFrame()
        self.hero_strip.setObjectName('heroStrip')
        self.hero_strip.setMaximumWidth(d.EDITOR_MAX_WIDTH + 60)
        self.hero_strip.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        vbox = QVBoxLayout(self.hero_strip)
        # Equal padding above and below; the meter is drawn inside the bottom padding,
        # so the strip has one height whether or not it shows.
        pad = d.SPACE_S + d.METER_HEIGHT // 2 + 1
        vbox.setContentsMargins(d.SPACE_M, pad, d.SPACE_M, pad)
        vbox.setSpacing(d.SPACE_S)

        top = QHBoxLayout()
        top.setSpacing(d.SPACE_S)

        self.state_lamp = QLabel('WARMING UP')
        self.state_lamp.setObjectName('stateLamp')
        top.addWidget(self.state_lamp)

        self.status_label = QLabel()
        self.status_label.setObjectName('heroStatus')
        self.status_label.setTextFormat(Qt.PlainText)
        self.status_label.setWordWrap(True)
        # Accessible name stays the text itself so screen readers and UI tests read it.
        self.status_label.setAccessibleDescription('Status')
        top.addWidget(self.status_label, 1)

        self.hero_hint = QLabel()
        self.hero_hint.setObjectName('heroHint')
        self.hero_hint.setTextFormat(Qt.PlainText)
        self.hero_hint.hide()
        top.addWidget(self.hero_hint)

        self.timer_label = QLabel()
        self.timer_label.setObjectName('heroTimer')
        self.timer_label.setTextFormat(Qt.PlainText)
        top.addWidget(self.timer_label)

        vbox.addLayout(top)
        self.tape_meter = TapeMeter(self.hero_strip)
        self.busy = self.tape_meter

        outer.addStretch(1)
        outer.addWidget(self.hero_strip, 10000)  # flush with the 12 px edge until its max width
        outer.addStretch(1)
        return wrap

    def _build_dock(self):
        """Bottom Field Recorder Instrument Dock: Speak · Refine · Ship."""
        wrap = QWidget()
        wrap.setObjectName('dockWrap')
        outer = QHBoxLayout(wrap)
        outer.setContentsMargins(d.SPACE_M, d.SPACE_S, d.SPACE_M, d.SPACE_M)
        outer.setSpacing(0)

        self.dock = QFrame()
        self.dock.setObjectName('dock')
        self.dock.setMaximumWidth(d.EDITOR_MAX_WIDTH + 60)
        self.dock.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.dock_vbox = QVBoxLayout(self.dock)
        self.dock_vbox.setContentsMargins(d.SPACE_S, d.SPACE_S, d.SPACE_S, d.SPACE_S)
        self.dock_vbox.setSpacing(d.SPACE_S)

        self.dock_row1_widget = QWidget()
        self.dock_row1 = QHBoxLayout(self.dock_row1_widget)
        self.dock_row1.setContentsMargins(0, 0, 0, 0)
        self.dock_row1.setSpacing(d.SPACE_S)

        self.dock_row2_widget = QWidget()
        self.dock_row2 = QHBoxLayout(self.dock_row2_widget)
        self.dock_row2.setContentsMargins(0, 0, 0, 0)
        self.dock_row2.setSpacing(d.SPACE_S)

        self.record_button = QPushButton('●  Record')
        self.record_button.setObjectName('recordBtn')
        self.record_button.setAccessibleName('Record')
        self.record_button.setCursor(Qt.PointingHandCursor)
        self.record_button.setMinimumHeight(d.CONTROL_HEIGHT)
        self.record_button.setMinimumWidth(d.RECORD_WIDTH)  # Record and Stop, same width
        self.record_button.clicked.connect(lambda: self.perform(self.toggle_recording))

        self.dock_div1 = QFrame()
        self.dock_div1.setObjectName('dockDivider')
        self.dock_div2 = QFrame()
        self.dock_div2.setObjectName('dockDivider')

        self.copy_clear_button = QPushButton('Copy && Clear')
        self.copy_clear_button.setObjectName('copyClearBtn')
        self.copy_clear_button.setToolTip(
            'Copy all text and start afresh. A draft with a title stays in Drafts; '
            'an untitled one is deleted (Ctrl+Shift+X)')
        self.copy_clear_button.setAccessibleName('Copy and clear')
        self.copy_clear_button.setCursor(Qt.PointingHandCursor)
        self.copy_clear_button.clicked.connect(lambda: self.actions_by_name['copy-clear'].trigger())

        self.copy_all_button = self._tool('Copy all', 'Copy the whole draft (Ctrl+Shift+C)', 'copy-all')
        height = self.cleanup_view.clean_button.sizeHint().height()
        for control in (self.record_button, self.copy_clear_button, self.copy_all_button):
            control.setFixedHeight(height)

        self.dock_vbox.addWidget(self.dock_row1_widget)
        self.dock_vbox.addWidget(self.dock_row2_widget)

        outer.addStretch(1)
        outer.addWidget(self.dock, 10000)
        outer.addStretch(1)
        return wrap

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)

    def _apply_responsive_layout(self, width=None):
        """Switch cleanly between single-row wide dock and two-row narrow dock."""
        total_w = self.width() if width is None else width
        view = self.cleanup_view
        panel_width = self.panel_width(total_w)
        room = self.panel_fits(total_w)
        if room:
            self.panel_swapped = False
            show_panel, show_stage = view.panel_wanted, True
        else:
            # No room for both: the panel makes way, and the Suggestions button
            # swaps it with the draft instead. The saved choice stays as it was.
            show_panel, show_stage = self.panel_swapped, not self.panel_swapped
        panel_w = panel_width if show_panel and show_stage else 0
        stage_w = total_w - panel_w
        self._stage_width = stage_w
        narrow_header = total_w < d.HEADER_COMPACT
        narrow_dock = True  # one row never fits within the dock's maximum width
        view.compact = stage_w < d.DOCK_COMPACT
        if view.compact:  # no room for the steady width; let it shrink
            view.version_menu.setMinimumWidth(0)
            view.version_menu.setMaximumWidth(16777215)
        else:
            view.version_menu.setFixedWidth(view.version_width)
        view.purpose.setPlaceholderText('Purpose' if view.compact else 'Purpose (optional)')
        state = (narrow_header, narrow_dock, show_panel, show_stage, panel_width, view.compact)
        view.panel_button.setChecked(show_panel)  # a click toggles it even when nothing moves
        if state == self._narrow:
            return
        self._narrow = state
        view.panel.setVisible(show_panel)
        view.panel_button.setChecked(show_panel)
        view.panel_caption.setText(PANEL_HINT if show_stage else PANEL_HINT_SWAPPED)
        view.revert_button.setVisible(not view.compact)  # greyed when there is nothing to revert
        self.stage.setVisible(show_stage)
        if show_stage:
            view.panel.setFixedWidth(panel_width)
        else:
            view.panel.setMinimumWidth(0)
            view.panel.setMaximumWidth(16777215)
        # Narrow: New moves into ☰ and the microphone list shows only its glyph,
        # so Drafts can stay.
        self.new_button.setVisible(not narrow_header)
        self.microphone.set_compact(narrow_header)
        self.microphone.setMinimumWidth(d.CHEVRON_ROOM * 2 if narrow_header else 150)
        self.microphone.setMaximumWidth(d.CHEVRON_ROOM * 2 if narrow_header else 260)

        self._clear_layout(self.dock_row1)
        self._clear_layout(self.dock_row2)
        if narrow_dock:
            self.dock_div1.hide()
            self.dock_div2.hide()
            self.dock_row1.addWidget(self.record_button, 1)
            self.dock_row1.addWidget(self.copy_clear_button, 1)
            self.dock_row1.addWidget(self.copy_all_button)
            self.dock_row2.addWidget(self.cleanup_view.bar, 1)
            self.cleanup_view.bar.show()
            self.dock_row2_widget.show()
        else:
            self.dock_row2_widget.hide()
            self.dock_div1.show()
            self.dock_div2.show()
            self.dock_row1.addWidget(self.record_button)
            self.dock_row1.addWidget(self.dock_div1)
            self.dock_row1.addWidget(self.cleanup_view.bar, 1)
            self.dock_row1.addWidget(self.dock_div2)
            self.dock_row1.addWidget(self.copy_clear_button)
            self.dock_row1.addWidget(self.copy_all_button)
            self.cleanup_view.bar.show()
        self.dock.updateGeometry()
        self.dock.adjustSize()
        self._set_tab_order()  # rebuilding the dock rows reorders Tab

    @staticmethod
    def panel_width(total_w):
        return d.PANEL_WIDTH if total_w - d.PANEL_WIDTH >= d.MIN_WINDOW_WIDTH else d.PANEL_NARROW

    def panel_fits(self, total_w):
        """Room for the draft and the Suggestions panel side by side."""
        return total_w - self.panel_width(total_w) >= d.MIN_WINDOW_WIDTH

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._apply_responsive_layout(self.width())

    def nativeEvent(self, event_type, message):
        """Windows tells every window when devices are added or removed."""
        timer = getattr(self, 'device_timer', None)  # messages arrive while it is being built
        if timer is not None and _is_windows_message(event_type) and _is_device_change(message):
            timer.start()
        return super().nativeEvent(event_type, message)

    def changeEvent(self, event):
        super().changeEvent(event)
        if (event.type() == QEvent.Type.ActivationChange and self.isActiveWindow()
                and getattr(self, '_listed_at', None) is not None and self._stop_watching is None
                and time.monotonic() - self._listed_at > 10):
            self.refresh_sources()  # back from another app: catch a change Windows didn't announce
        if (event.type() == QEvent.Type.ActivationChange and self.isActiveWindow()
                and not self.controller.recording and self._pill_state not in ('transcribing',)):
            self._hide_overlay()  # a Saved pill from another app has done its job
        if event.type() == QEvent.Type.PaletteChange and not self._updating_theme:
            app = QApplication.instance()
            if app is not None:
                dark = d.is_dark(app)
                if dark != self._dark_theme:
                    self._dark_theme = dark
                    self._updating_theme = True
                    try:
                        app.setStyleSheet(d.stylesheet(dark))
                    finally:
                        self._updating_theme = False

    def _editor_menu(self, point):
        menu = self.editor.createStandardContextMenu()
        menu.addSeparator()
        menu.addAction(self.actions_by_name['move-line-up'])
        menu.addAction(self.actions_by_name['move-line-down'])
        menu.exec(self.editor.mapToGlobal(point))

    def _build_notice(self):
        """Brief feedback such as "Copied and cleared", with its button (Qt has no toasts)."""
        self.notice = QFrame()
        self.notice.setObjectName('notice')
        self.notice.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        row = QHBoxLayout(self.notice)
        row.setContentsMargins(d.SPACE_L, d.SPACE_XS, d.SPACE_L, d.SPACE_XS)
        self.notice_text = QLabel()
        self.notice_text.setTextFormat(Qt.PlainText)
        row.addWidget(self.notice_text, 1)
        self.notice_button = QPushButton('Undo')
        self.notice_button.setCursor(Qt.PointingHandCursor)
        self.notice_button.clicked.connect(self._notice_clicked)
        row.addWidget(self.notice_button)
        # One height, with or without its button.
        self.notice_button.ensurePolished()
        self.notice.setMinimumHeight(self.notice_button.sizeHint().height() + 2 * d.SPACE_XS
                                     + 2 * d.SPACE_S)
        self.notice.hide()
        self._notice_action = None
        self.notice_timer.timeout.connect(self.dismiss_notice)
        return self.notice

    def show_notice(self, text, button=None, action=None, seconds=FEEDBACK_SECONDS):
        self.notice_timer.setInterval(seconds * 1000)
        self.notice_text.setText(text)
        self.notice_button.setVisible(button is not None)
        if button:
            self.notice_button.setText(button)
        self._notice_action = action
        self.notice.show()
        self.notice_timer.start()

    def dismiss_notice(self):
        self.notice_timer.stop()
        self._notice_action = None
        self.notice.hide()

    def _notice_clicked(self):
        action = self._notice_action
        self.dismiss_notice()
        if action is not None:
            self.perform(action)

    def _build_tray(self):
        tray = QSystemTrayIcon(app_icon(), self)
        menu = QMenu()
        menu.addAction('Show Dogspeak', self.show_window)
        self.tray_record = menu.addAction('Record', lambda: self.perform(self.toggle_recording))
        menu.addAction('New draft', lambda: self.perform(self._new_from_tray))
        menu.addAction('Copy all', lambda: self.perform(self.copy_all))
        menu.addSeparator()
        menu.addAction('Quit', lambda: self.perform(self.quit_session))
        tray.setContextMenu(menu)
        self._tray_menu = menu
        tray.activated.connect(
            lambda reason: self.show_window() if reason in (
                QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) else None)
        tray.setToolTip('Dogspeak')
        tray.show()
        return tray

    def _new_from_tray(self):
        self.new_draft()
        self.show_window()

    # Shortcut
    def _register_shortcut(self, text):
        problem = self.hotkeys.set_shortcut(text, lambda: self.perform(self.toggle_recording))
        self.controller.shortcut_label = (hotkeys.label(text) if problem is None
                                          else IN_WINDOW_SHORTCUT)
        return problem

    def apply_shortcut(self, text):
        """Settings changed the shortcut. Returns None, or why it can't be used."""
        old = self.controller.store.get_setting('hotkey', hotkeys.DEFAULT) or hotkeys.DEFAULT
        problem = self._register_shortcut(text)
        if problem:
            self._register_shortcut(old)
            return problem
        self.controller.store.set_setting('hotkey', text)
        self.shortcut_problem = None
        if self.controller.ready and self.controller.state == 'ready':
            self.controller.status('ready', self.controller._ready_message())
        return None

    # Drafts and editing
    def _new_document(self):
        document = QTextDocument(self)
        document.setDocumentLayout(QPlainTextDocumentLayout(document))
        document.setDefaultFont(self.editor.font())
        document.contentsChanged.connect(self._changed)
        return document

    def _insertion_point(self):
        # With the window closed the cursor can't be seen, so it is no choice of the user's.
        if not self.isVisible():
            return None
        return self.editor.insertion_point()

    def _hold_result(self, event):
        wait = self.typing_pause - (self.controller.clock() - self.last_edit)
        if wait <= 0:
            return False
        QTimer.singleShot(int(wait * 1000) + 1, lambda: self.controller._event(event))
        return True

    def refresh_sources(self):
        """List the microphones again, off the UI thread (listing may block)."""
        c = self.controller
        if self.closing or c.closed:
            return
        if self._listing:  # one listing at a time; repeat once it is done
            self._list_again = True
            return
        self._listing, self._list_again = True, False
        self._listed_at = time.monotonic()
        provider = self._sources_provider

        def discover():
            try:
                sources = provider()
            except Exception:
                sources = None  # keep the list as it is
            c.dispatch(self._sources_listed, sources)
        c.spawn(discover)

    def _sources_listed(self, sources):
        self._listing = False
        if sources is not None:
            self._set_sources(sources)
        if self._list_again:
            self.refresh_sources()

    def _set_sources(self, sources):
        """Show the microphones as they are now. The chosen one stays chosen while it is
        unplugged (recording falls back to the system default) and is picked again when
        it comes back; only the person's own pick is saved."""
        if self.closing:
            return False
        names = [None] + [source['name'] for source in sources]
        labels = ['System default'] + [source['description'] for source in sources]
        shown = [self.microphone.itemText(i) for i in range(self.microphone.count())]
        c = self.controller
        wanted = names.index(c.source) if c.source in names else 0
        if names != self.sources or labels != shown or self.microphone.currentIndex() != wanted:
            self.updating_sources = True
            if names != self.sources or labels != shown:
                self.sources = names
                self.microphone.clear()
                self.microphone.addItems(labels)
            self.microphone.setCurrentIndex(wanted)
            self.updating_sources = False
        self._show_microphone()
        return False

    def _show_microphone(self):
        text = self.microphone.currentText()
        c = self.controller
        if c.source and c.source not in self.sources:
            text += ' (the chosen microphone is unplugged)'
        self.microphone.setToolTip(f'Microphone: {text}')

    def _microphone_changed(self, index):
        """The person picked a microphone (activated fires even for the same one)."""
        if self.updating_sources or not 0 <= index < len(self.sources):
            return
        self.controller.source = self.sources[index]
        self._show_microphone()
        self.perform(lambda: self.controller.store.set_setting(
            'microphone', self.controller.source or ''))

    def perform(self, fn):
        try:
            return fn()
        except Exception as exc:
            self.controller.status('error', str(exc))

    def _changed(self, title=False):
        if self.rendering or self.closing:
            return
        self.dismiss_notice()  # Undo only applies to the text it cleared
        if not title:
            self.last_edit = self.controller.clock()
        self.controller.edit(self.title_entry.text(), self.editor.text())
        self.save_timer.start()
        self._update_clear_actions()

    def _autosave(self):
        self.perform(self.controller.flush)
        self.cleanup_view.refresh()  # the shown version follows undo and typing

    def render_draft(self, draft, append=False, at=None):
        switching = self.displayed_draft != draft.id
        if switching:
            self.dismiss_notice()
        self.displayed_draft = draft.id
        self.rendering = True
        try:
            document = self.documents.get(draft.id)
            if document is not None:
                if self.editor.document() is not document:
                    self.editor.setDocument(document)
                append = True
            else:
                document = self._new_document()
                self.documents[draft.id] = document
                self.editor.setDocument(document)
                append = False
            if append:
                old = document.toPlainText()
                start = len(old) if at is None else at
                added = draft.content[start:start + len(draft.content) - len(old)]
                if draft.content != old[:start] + added + old[start:]:
                    raise RuntimeError('Draft changed outside the editor; reopen it to reconcile')
                if added:
                    cursor = QTextCursor(document)
                    cursor.setPosition(to_qt(old, start))
                    cursor.beginEditBlock()
                    cursor.insertText(added)
                    cursor.endEditBlock()
                    if at is not None:
                        # After the words, not their separator: they must stay in view.
                        shown = self.editor.textCursor()
                        shown.setPosition(to_qt(draft.content, start + len(added.rstrip())))
                        self.editor.setTextCursor(shown)
            else:
                document.setUndoRedoEnabled(False)
                document.setPlainText(draft.content)
                self.editor.format_document(document)
                document.setUndoRedoEnabled(True)
            shown_title = '' if draft.title == UNTITLED else draft.title
            if self.title_entry.text() != shown_title:
                self.title_entry.setText(shown_title)
                self.title_entry.setCursorPosition(0)
        finally:
            self.rendering = False
        if switching:
            self.editor.moveCursor(QTextCursor.End)
            self.editor.setFocus()
        self.editor.ensureCursorVisible()
        if switching:
            self.cleanup_view.refresh()
        self._update_clear_actions()

    def replace_text(self, draft_id, text):
        """Swap a draft's whole text as one undoable step (Ctrl+Z brings it back)."""
        document = self.documents.get(draft_id)
        if document is None:
            return
        self.dismiss_notice()
        self.rendering = True
        try:
            cursor = QTextCursor(document)
            cursor.beginEditBlock()
            cursor.select(QTextCursor.Document)
            cursor.insertText(text)
            cursor.endEditBlock()
        finally:
            self.rendering = False

    def set_locked(self, locked):
        """While Clean up rewrites this draft, it can't be edited."""
        self.editor.setReadOnly(locked)
        self._update_clear_actions()
        if self.editor.property('locked') != locked:
            self.editor.setProperty('locked', locked)
            _repolish(self.editor)

    def _status_changed(self):
        # States and their wording only; transcripts never reach the status line.
        c = self.controller
        shown = (c.state, c.message)
        if shown != self._logged_status:
            self._logged_status = shown
            log.info('status %s: %s', c.state, c.message)
        self.render_status()

    def _set_hero_tone(self, tone, lamp_text, lamp_style):
        if self.hero_strip.property('tone') != tone:
            self.hero_strip.setProperty('tone', tone)
            _repolish(self.hero_strip)
        if self.state_lamp.text() != lamp_text:
            self.state_lamp.setText(lamp_text)
        if self.state_lamp.property('lamp') != lamp_style:
            self.state_lamp.setProperty('lamp', lamp_style)
            _repolish(self.state_lamp)

    def render_status(self):
        c = self.controller
        recording = c.recording
        cleanup = self.cleanup
        message = c.message
        if c.state == 'ready' and self.shortcut_problem:
            message = self.shortcut_problem

        started_at = c.recording_job['started_at'] if recording else c.started_at
        elapsed = max(0.0, c.clock() - started_at)
        elapsed_int = int(elapsed)
        phase = (elapsed % 1.8) / 1.8

        hint = ''
        meter_mode = 'hidden'
        meter_fraction = 0.0

        if recording:
            near = elapsed_int >= NEAR_CAP_SECONDS
            left = max(0, MAX_RECORDING_SECONDS - elapsed_int)
            tone = 'nearcap' if near else 'recording'
            lamp = f'● ON AIR · {left}s LEFT' if near else '● ON AIR'
            timer_text = format_cap_readout(elapsed_int)
            hint = 'Enter stops · Esc cancels'
            meter_mode = tone
            meter_fraction = min(1.0, elapsed / MAX_RECORDING_SECONDS)
            self._set_hero_tone(tone, lamp, tone)
        elif c.state == 'transcribing':
            self._set_hero_tone('transcribing', 'ON THIS PC', 'transcribing')
            timer_text = format_duration(elapsed_int)
            hint = 'Esc drops'
            meter_mode = 'transcribing'
        elif cleanup.busy:
            # Clean up doesn't need the speech model, so it outranks "Loading model…".
            from .llm import provider_name
            cfg = cleanup.busy['config']
            name = provider_name(cfg['base_url'])
            short = name.split(' (', 1)[0].upper()
            is_local_llm = not cleanup.needs_key(cfg['base_url'])
            message = f'Sending this draft to {name}… Esc cancels.'
            lamp = f'LOCAL LLM · {short}' if is_local_llm else f'↗ EXTERNAL · {short}'
            llm_elapsed = max(0.0, time.monotonic() - cleanup.busy.get('started_at', time.monotonic()))
            phase = (llm_elapsed % 1.8) / 1.8
            self._set_hero_tone('llm', lamp, 'llm')
            timer_text = format_duration(int(llm_elapsed))
            hint = cfg.get('model') or ''
            meter_mode = 'llm'
        elif c.state == 'loading':
            self._set_hero_tone('loading', 'WARMING UP', 'loading')
            timer_text = format_duration(elapsed_int)
            hint = 'You can type while the speech model loads'
            meter_mode = 'loading'
        elif c.state == 'error':
            self._set_hero_tone('error', 'ERROR', 'error')
            timer_text = ''
        else:
            self._set_hero_tone('ready', 'STANDBY', 'ready')
            timer_text = f'Up to {MAX_RECORDING_LABEL} per take'

        self.status_label.setText(message)
        is_error = c.state == 'error' and not (recording or cleanup.busy)
        if self.status_label.property('error') != is_error:
            self.status_label.setProperty('error', is_error)
            _repolish(self.status_label)
        self.timer_label.setText(timer_text)
        self.hero_hint.setText(hint)
        self.hero_hint.setVisible(bool(hint) and self._stage_width >= d.NARROW_BREAKPOINT)
        ready = (c.state == 'ready' and not recording and not cleanup.busy
                 and message.startswith('Ready'))  # not "No speech detected" and the like
        if self.status_label.property('link') != ready:
            self.status_label.setProperty('link', ready)
            self.status_label.setCursor(Qt.PointingHandCursor if ready else Qt.ArrowCursor)
            self.status_label.setToolTip('Change the shortcut in Settings' if ready else '')
            _repolish(self.status_label)
        self.tape_meter.set_state(meter_mode, meter_fraction, phase)

        self.record_button.setText('■  Stop' if recording else '●  Record')
        self.record_button.setAccessibleName('Stop' if recording else 'Record')
        self.record_button.setToolTip(f'{"Stop" if recording else "Record"} ({c.shortcut_label})')
        if self.record_button.property('recording') != recording:
            self.record_button.setProperty('recording', recording)
            _repolish(self.record_button)
        self.record_button.setEnabled(not c.closed and (recording or c.engine_failed or (
            c.ready and not c.pending and not c.recording_job)))
        self.actions_by_name['toggle-recording'].setText('Stop' if recording else 'Record')
        self.microphone.setEnabled(not recording and not c.recording_job)
        self.cleanup_view.clean_button.setEnabled(cleanup.can_start())
        self._update_clear_actions()
        if self.tray is not None:
            self.tray_record.setText(f'{"Stop" if recording else "Record"} ({c.shortcut_label})')
            self.tray.setToolTip(f'Dogspeak · {message}'[:120])
        self._sync_overlay()

    def show_drafts(self):
        self.controller.flush()
        self.show_window()
        anchor = self.open_button if self.open_button.isVisible() else self.menu_button
        self.drafts_dialog = DraftsDialog(self, anchor)
        self.drafts_dialog.show()
        self.drafts_dialog.rows.setFocus()
        QTimer.singleShot(0, self.drafts_dialog.rows.doItemsLayout)  # at its final width
        return self.drafts_dialog

    def show_settings(self):
        self.show_window()
        self.settings_dialog = SettingsDialog(self, self.cleanup)
        self.settings_dialog.open()
        return self.settings_dialog

    def _blank(self):
        c = self.controller
        return c.is_blank(c.title, c.content)

    def _drop_blank(self, draft_id):
        """A blank draft you leave is tidied away, so Drafts holds only real writing."""
        if self.controller.drop_if_blank(draft_id):
            self.documents.pop(draft_id, None)

    def new_draft(self):
        c = self.controller
        if not self._blank():  # a blank draft already is a new one
            left = c.draft.id
            c.new_draft()
            self._drop_blank(left)
        self.editor.setFocus()

    def open_draft(self, draft_id):
        c = self.controller
        left = c.draft.id
        c.open_draft(draft_id)
        self._drop_blank(left)

    def ask_delete_open_draft(self):
        c = self.controller
        c.flush()
        title = c.title.strip()
        name = f'“{title}”' if title and title != UNTITLED else 'this draft'
        box = QMessageBox(QMessageBox.Warning, f'Delete {name}?',
                          f'Delete {name}, with its transcripts and versions? '
                          'This can’t be undone.', QMessageBox.Cancel, self)
        delete = box.addButton('Delete', QMessageBox.DestructiveRole)
        box.setDefaultButton(QMessageBox.Cancel)
        box.exec()
        if box.clickedButton() is delete:
            self.delete_draft(c.draft.id)
            self.editor.setFocus()
        return box

    def delete_draft(self, draft_id):
        displayed = self.displayed_draft
        if self.perform(lambda: self.controller.delete_draft(draft_id)):
            self.documents.pop(draft_id, None)
            if displayed == draft_id:
                self.displayed_draft = None
                self.render_draft(self.controller.draft)
            return True
        self.render_status()
        return False

    def copy_all(self):
        QGuiApplication.clipboard().setText(self.editor.text())

    def copy_all_and_say(self):
        self.copy_all()
        self.show_notice('Copied. Paste it with Ctrl+V.')

    def _read_clipboard(self):
        return QGuiApplication.clipboard().text()

    def _can_clear(self):
        c = self.controller
        return not (self.closing or c.closed or c.recording_job or c.pending
                    or self.cleanup.busy) and bool(self.editor.text())

    def _update_clear_actions(self):
        enabled = self._can_clear()
        for name in ('copy-clear', 'clear'):
            self.actions_by_name[name].setEnabled(enabled)
        self.copy_clear_button.setEnabled(enabled)
        c = self.controller
        self.actions_by_name['delete-draft'].setEnabled(not (
            self.closing or c.closed or c.recording_job or c.pending or self.cleanup.busy))
        has_text = bool(self.editor.text())
        self.actions_by_name['copy-all'].setEnabled(has_text)
        self.copy_all_button.setEnabled(has_text)
        self.cleanup_view.clean_button.setEnabled(self.cleanup_view.can_press())
        document, editable = self.editor.document(), not self.editor.isReadOnly()
        self.actions_by_name['undo'].setEnabled(editable and document.isUndoAvailable())
        self.actions_by_name['redo'].setEnabled(editable and document.isRedoAvailable())

    def clear_text(self, copied=False):
        """Empty the draft's text as one undo step; the title, transcripts and versions stay."""
        if not self._can_clear():
            return False
        document = self.editor.document()
        cursor = QTextCursor(document)
        cursor.beginEditBlock()
        cursor.select(QTextCursor.Document)
        cursor.removeSelectedText()
        cursor.endEditBlock()
        self.editor.setFocus()
        self.cleanup_view.refresh()

        def undo():
            if self.editor.document() is document and document.isUndoAvailable():
                document.undo()
                self.editor.setFocus()
        self.show_notice('Copied and cleared' if copied else 'Cleared', 'Undo', undo)
        self._update_clear_actions()
        return True

    def copy_and_clear(self):
        """Copy, read the clipboard back, and clear only if it really holds the text."""
        if not self._can_clear():
            return False
        text = self.editor.text()
        try:
            self.copy_all()
            copied = self._read_clipboard()
        except Exception:
            copied = None
        # Windows stores line breaks as CRLF on the clipboard.
        if copied is None or copied.replace('\r\n', '\n') != text:
            self.show_notice('Clipboard could not be verified. Text kept.')
            return False
        # A titled draft is a working document: it stays in Drafts and the next note
        # starts fresh. An untitled one is a throwaway (a prompt, a message): it is
        # deleted, so Drafts does not fill up with them (Frank, 2026-11-28).
        c = self.controller
        c.flush()
        kept, title = c.draft.id, c.title.strip()
        c.new_draft()
        fresh = c.draft.id
        if title and title != UNTITLED:
            def back():
                self.open_draft(kept)
                self.editor.setFocus()
            self.show_notice(f'Copied. “{title}” stays in Drafts.', 'Undo',
                             lambda: self.perform(back), seconds=10)
        else:
            self.delete_draft(kept)

            def back():  # the text comes back as a new untitled draft
                if c.draft.id != fresh or self.editor.text():
                    self.new_draft()
                self.editor.textCursor().insertText(text)
                self.editor.setFocus()
            self.show_notice('Copied and cleared.', 'Undo', lambda: self.perform(back), seconds=10)
        self.editor.setFocus()
        self._update_clear_actions()
        return True

    def import_audio_dialog(self):
        path, _filter = QFileDialog.getOpenFileName(self, 'Import audio file', str(Path.home()),
                                                    AUDIO_FILTER)
        if path:
            self.controller.import_audio(path)

    def show_window(self):
        """Bring the window forward as it was. showNormal() would also un-maximize it."""
        if self.isMinimized():
            self.setWindowState(self.windowState() & ~Qt.WindowMinimized)
        self.show()
        self.raise_()
        self.activateWindow()

    # Keys while recording, when the window has focus.
    def handle_session_key(self, key):
        if QApplication.activeModalWidget() is not None:
            return False  # Esc closes the dialog; it must not drop a transcript
        c = self.controller
        if key == Qt.Key_Escape and self.cleanup.busy and not c.recording_job:
            return self.cleanup.cancel()
        if key in (Qt.Key_Return, Qt.Key_Enter):
            if c.recording:
                c.stop_recording()
                return True
            return False
        if key == Qt.Key_Escape:
            return bool(c.cancel_recording())
        return False

    def eventFilter(self, watched, event):
        if watched is self.hero_strip and event.type() == QEvent.Type.Resize:
            strip = self.hero_strip.rect()
            self.tape_meter.setGeometry(d.SPACE_M, strip.height() - d.METER_HEIGHT - 3,
                                        strip.width() - 2 * d.SPACE_M, d.METER_HEIGHT)
        if (watched is self.status_label and event.type() == QEvent.Type.MouseButtonRelease
                and event.button() == Qt.LeftButton and self.status_label.property('link')):
            self.show_settings().shortcut.setFocus()
            return True
        if (event.type() == event.Type.KeyPress and isinstance(watched, QWidget)
                and watched.window() is self and not event.modifiers()
                & (Qt.ControlModifier | Qt.AltModifier | Qt.ShiftModifier)):
            if event.key() in (Qt.Key_Escape, Qt.Key_Return, Qt.Key_Enter):
                handled = self.perform(lambda: self.handle_session_key(event.key()))
                if handled:
                    self.render_status()
                    return True
        return False

    # Recording, and the pill that shows it over other apps.
    def toggle_recording(self):
        c = self.controller
        if c.toggle_recording():
            if c.recording and self.panel_swapped:
                self.panel_swapped = False  # you are speaking into the draft: show it
                self._apply_responsive_layout()
            return True
        # A refused global shortcut must say why; the editor may be hidden.
        if not self.isActiveWindow():
            if c.state == 'error':
                self._overlay_flash('error', c.message, '', 4000)
            elif c.state == 'loading' and c.message.startswith('Restarting'):
                self._announce_ready = True
                self._overlay_flash('info', 'Restarting the model…', 'Try again in a moment', 2500)
            elif not c.ready:
                self._announce_ready = True
                self._overlay_flash('info', 'Dogspeak is loading…', 'Try again in a moment', 2500)
            elif c.pending or c.recording_job:
                self._overlay_flash('info', 'Still transcribing', 'Esc drops it', 2000)
            else:
                self._overlay_flash('info', 'Finishing the last recording', 'Try again in a moment', 1500)
        return False

    def _stop_hint(self):
        if self.hotkeys.available:
            return 'Enter stops · Esc cancels'
        return f'{self.controller.shortcut_label} stops' + (
            ' · Esc cancels' if self.isActiveWindow() else '')

    def _overlay_target(self):
        c = self.controller
        if c.focused():
            return None  # the status strip says it; the pill is for other apps
        if c.recording:
            elapsed = max(0.0, c.clock() - c.recording_job['started_at'])
            elapsed_int = int(elapsed)
            warn = elapsed_int >= NEAR_CAP_SECONDS
            left = max(0, MAX_RECORDING_SECONDS - elapsed_int)
            title = f'ON AIR  {format_cap_readout(elapsed_int)}' + (f' · {left}s left' if warn else '')
            return ('recording', title, self._stop_hint(),
                    min(1.0, elapsed / MAX_RECORDING_SECONDS), warn)
        if c.state == 'transcribing' and (c.pending or c.recording_job):
            return 'transcribing', c.message, 'Esc drops this result', None, False
        return None

    def _sync_overlay(self):
        c = self.controller
        if c.closed:
            self._hide_overlay()
            return
        busy = bool(c.recording or (c.state == 'transcribing' and (c.pending or c.recording_job)))
        if busy:
            if not self._job_seen:
                self.dismiss_notice()  # an old notice must not sit under ON AIR
            self._job_seen = True
        elif self._job_seen:
            self._job_seen = False
            # With Dogspeak in front there is no pill; say what happened here instead.
            if self._pill_state not in ('recording', 'transcribing'):
                if c.outcome == 'empty':
                    self.show_notice('No speech detected. Nothing was added.')
                elif c.outcome == 'cancelled':
                    self.show_notice('Recording cancelled.')
        target = self._overlay_target()
        if target:
            self.pill_timer.stop()
            self._overlay_set(*target)
        elif self._pill_state in ('recording', 'transcribing'):
            # The job just ended; say how, briefly.
            if c.state == 'error':
                self._overlay_flash('error', c.message, '', 4000)
            elif c.outcome == 'saved':
                hint = ('Copied · paste with Ctrl+V · also in the draft' if self._copied
                        else 'Added to the draft')
                self._overlay_flash('saved', 'Saved', hint, 2000)
            elif c.outcome == 'empty':
                self._overlay_flash('info', 'No speech detected', '', 2000)
            elif c.outcome == 'cancelled':
                self._overlay_flash('info', 'Cancelled', '', 1200)
            else:
                self._hide_overlay()
            self._copied = False
        elif self._announce_ready and c.ready:
            self._announce_ready = False
            self._overlay_flash('info', 'Dogspeak is ready', f'{c.shortcut_label} to record', 2500)

    def _overlay_set(self, state, title, hint, progress=None, warn=False):
        self._pill_state = state
        shown = (state, title, hint, None if progress is None else round(progress, 2), warn)
        if shown != self._pill_shown:
            self._pill_shown = shown
            self.pill.show_state(state, title, hint, progress=progress, warn=warn)
        keys = {'recording': ('stop', 'cancel'), 'transcribing': ('cancel',)}.get(state, ())
        self._set_keys(keys)

    def _set_keys(self, keys):
        if keys != self._pill_keys:
            self._pill_keys = keys
            self.hotkeys.set_session_keys(keys, self._overlay_key)

    def _overlay_flash(self, state, title, hint, milliseconds):
        self._overlay_set(state, title, hint)
        self.pill_timer.start(milliseconds)

    def _hide_overlay(self):
        self.pill_timer.stop()
        self._pill_state = ''
        self._pill_shown = None
        self.pill.hide_state()
        self._set_keys(())

    def _overlay_key(self, key):
        c = self.controller
        if key == 'stop' and c.recording:
            self.perform(c.stop_recording)
        elif key == 'cancel':
            self.perform(c.cancel_recording)
        self.render_status()

    def _copy_transcript(self, text):
        # Windows lets an app in the background set the clipboard.
        QGuiApplication.clipboard().setText(text)
        self._copied = True

    # Closing
    def closeEvent(self, event):
        if self.closing:
            event.accept()
            return
        try:
            self.controller.flush()
        except Exception as exc:
            self.controller.status(
                'error', f'Could not save draft: {exc}. Draft kept open; retry saving or copy '
                         'the text before discarding.')
            event.ignore()
            self._show_save_error()
            return
        event.ignore()
        self.hide()
        log.info('window hidden; still running')
        if self.tray is not None and not self._tray_hint_shown:
            self._tray_hint_shown = True
            self.tray.showMessage('Dogspeak is still running',
                                  f'{self.controller.shortcut_label} records from any app. '
                                  'Quit from the tray icon to free the memory.',
                                  QSystemTrayIcon.Information, 4000)

    def _pause(self):
        self.closing = True
        self.save_timer.stop()
        self.tick_timer.stop()
        self.setEnabled(False)
        self.status_label.setText('Closing…')

    def _resume(self):
        self.closing = False
        self.setEnabled(True)
        self.tick_timer.start()
        if self.controller.dirty:
            self.save_timer.start()
        self.render_status()
        self.editor.setFocus()

    def _show_save_error(self):
        box = QMessageBox(QMessageBox.Warning, 'Could not save draft', self.controller.message,
                          QMessageBox.NoButton, self)
        keep = box.addButton('Keep editing', QMessageBox.RejectRole)
        copy = box.addButton('Copy text', QMessageBox.ActionRole)
        discard = box.addButton('Discard', QMessageBox.DestructiveRole)
        box.setDefaultButton(keep)
        box.exec()
        if box.clickedButton() is copy:
            self.copy_all()
        elif box.clickedButton() is discard:
            self._pause()
            self.controller.discard(done=self._closed)
        return box

    def quit_session(self):
        if self.closing:
            return
        log.info('quitting')
        self._pause()
        if not self.controller.close(done=self._closed):
            self._resume()
            self._show_save_error()

    def _closed(self):
        self.shutdown()
        QApplication.instance().quit()

    def shutdown(self):
        """Release the shortcut, the pill and the tray; the app is going away."""
        QApplication.instance().removeEventFilter(self)
        self.tick_timer.stop()
        self.pill_timer.stop()
        self.hotkeys.close()
        self.device_timer.stop()
        if self._stop_watching is not None:
            self._stop_watching()
            self._stop_watching = None
        self.pill.hide_state()
        if self.tray is not None:
            self.tray.hide()


class SingleInstance:
    """One Dogspeak per user. A second launch hands its command to the first and exits."""

    def __init__(self, name=None):
        self.name = name or f'Dogspeak-{getpass.getuser()}'
        self.server = None
        self.on_command = lambda command: None

    def send(self, command, timeout=1000, attempts=3):
        """Hand a command to the running Dogspeak. False only if none is running.

        The first instance answers "ok" once it has the whole line; without that
        answer a Windows named pipe can lose the line, so this tries again.
        """
        payload = (json.dumps(command) + '\n').encode('utf-8')
        running = False
        for _attempt in range(attempts):
            socket = QLocalSocket()
            socket.connectToServer(self.name)
            if not socket.waitForConnected(timeout):
                return running
            running = True
            if paths.WINDOWS:
                # Let the running instance bring its window to the front.
                import ctypes
                ctypes.windll.user32.AllowSetForegroundWindow(-1)
            socket.write(payload)
            socket.flush()
            socket.waitForBytesWritten(timeout)
            reply = b''
            while b'\n' not in reply and socket.waitForReadyRead(timeout):
                reply += bytes(socket.readAll())
            socket.disconnectFromServer()
            if reply.startswith(b'ok'):
                return True
        return running

    def listen(self):
        QLocalServer.removeServer(self.name)  # left behind by a crash
        self.server = QLocalServer()
        self.server.setSocketOptions(QLocalServer.UserAccessOption)
        self.server.newConnection.connect(self._connection)
        return self.server.listen(self.name)

    def _connection(self):
        while (socket := self.server.nextPendingConnection()) is not None:
            self._serve(socket)

    def _serve(self, socket):
        buffer = bytearray()
        done = []

        def read():
            buffer.extend(bytes(socket.readAll()))
            if done or b'\n' not in buffer:
                return
            done.append(True)
            line = bytes(buffer).split(b'\n', 1)[0]
            try:
                command = json.loads(line.decode('utf-8'))
            except ValueError:
                command = None
            socket.write(b'ok\n' if isinstance(command, dict) else b'bad\n')
            socket.flush()
            if isinstance(command, dict):
                # Answer first; the command may open dialogs or take a moment.
                QTimer.singleShot(0, lambda: self.on_command(command))
        socket.readyRead.connect(read)
        socket.disconnected.connect(socket.deleteLater)
        read()  # the line may already be here

    def close(self):
        if self.server is not None:
            self.server.close()


def platform_parts():
    """(recorder, list_sources, keyring, hotkeys_factory, sources_watcher) for this system."""
    if paths.WINDOWS:
        from .audio_portaudio import Recorder, list_sources
        from .credentials_keyring import Keyring
        # Windows announces device changes to the window; each listing rescans.
        return (Recorder(), lambda: list_sources(fresh=True), Keyring(),
                hotkeys.windows_hotkeys, None)
    from .audio import Recorder, list_sources, watch_sources
    try:
        from .credentials_keyring import Keyring
        keyring = Keyring()
    except ImportError:
        keyring = MemoryKeyring()
    return Recorder(), list_sources, keyring, None, watch_sources


class MemoryKeyring:
    """Development on Linux without the keyring package: keys last until Quit."""

    def __init__(self):
        self.keys = {}

    def get(self, address):
        return self.keys.get(address, '')

    def set(self, address, key):
        self.keys[address] = key

    def clear(self, address):
        self.keys.pop(address, None)


def command_from(args):
    if args.import_audio:
        return {'action': 'import-audio', 'path': str(Path(args.import_audio).resolve())}
    if args.toggle_recording:
        return {'action': 'toggle-recording'}
    return {'action': 'show'}


def run_command(window, command):
    action = command.get('action')
    log.info('command from another launch: %s', action)
    if action == 'toggle-recording':
        window.perform(window.toggle_recording)
    elif action == 'import-audio' and isinstance(command.get('path'), str):
        window.show_window()
        window.perform(lambda: window.controller.import_audio(command['path']))
    else:
        window.show_window()


def start_log():
    """app.log next to worker.log: states and errors, never what was said.

    pythonw.exe has no console, so without this an error would vanish.
    """
    folder = paths.state_dir()
    folder.mkdir(parents=True, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(folder / 'app.log', maxBytes=256 * 1024,
                                                   backupCount=1, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'))
    log.addHandler(handler)
    log.setLevel(logging.INFO)

    def unexpected(kind, value, trace):
        log.error('unexpected error', exc_info=(kind, value, trace))
        sys.__excepthook__(kind, value, trace)
    sys.excepthook = unexpected
    return handler


def main(argv=None):
    parser = argparse.ArgumentParser(prog='dogspeak', description='Dogspeak dictation scratchpad')
    parser.add_argument('--toggle-recording', action='store_true',
                        help='Start or stop recording in the running Dogspeak')
    parser.add_argument('--import-audio', metavar='FILE', help='Transcribe an audio file into this draft')
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    os.environ.setdefault('HF_HUB_OFFLINE', '1')
    os.environ.setdefault('TRANSFORMERS_OFFLINE', '1')
    if paths.WINDOWS:
        import ctypes
        # Taskbar grouping and icon belong to Dogspeak, not to pythonw.exe.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        # The installer checks this name to ask you to quit Dogspeak before it updates
        # or removes it. Held until the process ends.
        ctypes.windll.kernel32.CreateMutexW(None, False, APP_MUTEX)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName('Dogspeak')
    app.setApplicationDisplayName('Dogspeak')
    app.setWindowIcon(app_icon())
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(d.stylesheet(d.is_dark(app)))
    command = command_from(args)
    instance = SingleInstance()
    if instance.send(command):
        return 0
    instance.listen()
    start_log()
    log.info('started, pid %s', os.getpid())

    from .cleanup import Cleanup
    from .engine import EngineClient
    from .storage import Store
    recorder, list_sources, keyring, hotkeys_factory, watch_sources = platform_parts()
    data = paths.data_dir()
    data.mkdir(parents=True, mode=0o700, exist_ok=True)
    dispatcher = Dispatcher()
    controller = Controller(Store(data / 'dogspeak.sqlite3'), EngineClient, recorder, data,
                            dispatch=dispatcher, spawn=background, clock=time.monotonic)
    cleanup = Cleanup(controller, keyring)
    window = ScratchpadWindow(controller, list_sources, cleanup, hotkeys_factory,
                              sources_watcher=watch_sources)
    window.perform(controller.drop_blank_drafts)  # left by older versions or a crash
    instance.on_command = lambda cmd: run_command(window, cmd)

    def shutdown():
        try:
            controller.flush()
        except Exception:
            pass
        if not controller.closed:
            controller.spawn = lambda fn: fn()
            controller.dispatch = lambda fn, *a: fn(*a)
            controller.close()
        window.shutdown()
        instance.close()
    app.aboutToQuit.connect(shutdown)
    if hasattr(signal, 'SIGTERM') and not paths.WINDOWS:
        # Ctrl+C or a plain kill quits like Ctrl+Q, so no recorder is left behind.
        # Python only sees signals between Qt events, so wake it now and then.
        for number in (signal.SIGINT, signal.SIGTERM):
            signal.signal(number, lambda *_: QTimer.singleShot(0, window.quit_session))
        waker = QTimer(app, interval=500)
        waker.timeout.connect(lambda: None)
        waker.start()
    if command['action'] == 'toggle-recording':
        run_command(window, command)
    else:
        window.show()
        if command['action'] == 'import-audio':
            run_command(window, command)
    if window.shortcut_problem and window.tray is not None:
        window.tray.showMessage('Dogspeak', window.shortcut_problem, QSystemTrayIcon.Warning, 6000)
    return app.exec()


if __name__ == '__main__':
    raise SystemExit(main())
