"""Clean up widgets for the Qt window: dock controls, banner, suggestions panel, Settings."""
from datetime import datetime

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QFormLayout, QFrame, QGroupBox, QHBoxLayout,
    QKeySequenceEdit, QLabel, QLineEdit, QMenu, QPushButton, QScrollArea, QSizePolicy,
    QToolButton, QVBoxLayout, QWidget)

from . import hotkeys, llm
from . import qt_design as d
from .cleanup import PRESETS
from .qt_controls import ChevronButton, ChevronCombo


def _time(created_at):
    try:
        moment = datetime.fromisoformat(created_at).astimezone()
    except ValueError:
        return ''
    return moment.strftime('%I:%M %p').lstrip('0')


def caption(text, wrap=True):
    label = QLabel(text)
    label.setWordWrap(wrap)
    label.setProperty('muted', True)
    font = label.font()
    font.setPointSize(d.TEXT_CAPTION + 1)
    label.setFont(font)
    return label


PANEL_HINT = 'From the last clean up. Speak missing details into your draft, then dismiss.'
PANEL_HINT_SWAPPED = ('From the last clean up. Press Suggestions or Hide to go back to your '
                      'draft, speak the missing details, then dismiss them here.')


class CleanupView:
    """Owns the Clean up widgets of one window."""

    def __init__(self, window, cleanup):
        self.window, self.cleanup = window, cleanup
        self.updating = False
        self.compact = False  # a narrow dock: Revert moves into the versions menu
        cleanup.on_change = self.refresh
        cleanup.on_replace = window.replace_text

        # Dock controls for Purpose, Clean up, Revert and Versions
        self.bar = QWidget()
        bar = QHBoxLayout(self.bar)
        bar.setContentsMargins(0, 0, 0, 0)
        bar.setSpacing(d.SPACE_XS)

        self.purpose = QLineEdit(cleanup.purpose)
        self.purpose.setPlaceholderText('Purpose (optional)')
        self.purpose.setClearButtonEnabled(True)
        self.purpose.setMinimumWidth(120)
        self.purpose.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.purpose.setAccessibleName('Purpose')
        self.purpose.setToolTip('Optional purpose for Clean up (leave blank for general tidy-up)')
        self.purpose.textChanged.connect(self._purpose_changed)
        bar.addWidget(self.purpose, 1)

        self.purpose_menu = ChevronButton()
        self.purpose_menu.setObjectName('purposeMenu')
        self.purpose_menu.setToolTip('Choose a purpose')
        self.purpose_menu.setAccessibleName('Choose a purpose')
        menu = QMenu(self.purpose_menu)
        menu.aboutToShow.connect(lambda: self._fill_purposes(menu))
        self.purpose_menu.setMenu(menu)
        bar.addWidget(self.purpose_menu)

        self.clean_button = QPushButton('Clean up')
        self.clean_button.setObjectName('cleanBtn')
        self.clean_button.setDefault(False)
        self.clean_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.clean_button.setCursor(Qt.PointingHandCursor)
        self.clean_button.setToolTip('Clean up this draft with your configured model (Ctrl+Shift+L)')
        # The button greys out while Clean up runs, which would hand the keyboard
        # to the next control (a suggestion's ✕); keep it in the draft instead.
        self.clean_button.clicked.connect(
            lambda: (window.editor.setFocus(), window.perform(cleanup.start)))
        bar.addWidget(self.clean_button)

        self.revert_button = QPushButton('Revert')
        self.revert_button.setToolTip('Go back to the previous version')
        self.revert_button.setAccessibleName('Revert')
        self.revert_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.revert_button.setCursor(Qt.PointingHandCursor)
        self.revert_button.clicked.connect(lambda: window.perform(cleanup.revert))
        bar.addWidget(self.revert_button)

        self.version_menu = ChevronButton('No versions')
        self.version_menu.setObjectName('versions')
        self.version_menu.setToolTip('Versions of this draft (last 20)')
        self.version_menu.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        versions = QMenu(self.version_menu)
        versions.aboutToShow.connect(lambda: self._fill_versions(versions))
        self.version_menu.setMenu(versions)
        bar.addWidget(self.version_menu)

        # Banner: setup needed, or the last clean up failed.
        self.banner = QFrame()
        self.banner.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.banner.setObjectName('banner')
        banner = QHBoxLayout(self.banner)
        banner.setContentsMargins(d.SPACE_L, d.SPACE_S, d.SPACE_L, d.SPACE_S)
        self.banner_text = QLabel()
        self.banner_text.setWordWrap(True)
        self.banner_text.setTextFormat(Qt.PlainText)
        banner.addWidget(self.banner_text, 1)
        self.banner_button = QPushButton()
        self.banner_button.setCursor(Qt.PointingHandCursor)
        self.banner_button.clicked.connect(self._banner_clicked)
        banner.addWidget(self.banner_button)
        close = QToolButton()
        close.setObjectName('flatBtn')
        close.setText('✕')
        close.setToolTip('Dismiss')
        close.setAccessibleName('Dismiss')
        close.setCursor(Qt.PointingHandCursor)
        close.clicked.connect(self._dismiss_banner)
        banner.addWidget(close)
        self.banner.hide()

        # Suggestions panel
        self.panel_button = QToolButton()
        self.panel_button.setObjectName('suggestionsToggle')
        self.panel_button.setCheckable(True)
        self.panel_button.setToolTip('Show or hide suggestions')
        self.panel_button.setAccessibleName('Suggestions')
        self.panel_button.setCursor(Qt.PointingHandCursor)
        show = cleanup.store.get_setting('suggestions_panel', '1') != '0'
        self.panel_button.setChecked(show)
        self.panel_wanted = show
        self.panel_button.clicked.connect(lambda: self.show_panel(self.panel.isHidden()))
        self.panel = QFrame()
        self.panel.setObjectName('suggestionsPanel')
        self.panel.setFrameShape(QFrame.NoFrame)
        self.panel.setFixedWidth(d.PANEL_WIDTH)
        self._steady_dock()
        outer = QHBoxLayout(self.panel)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFocusPolicy(Qt.NoFocus)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        outer.addWidget(scroll)
        side = QWidget()
        side.setObjectName('suggestionsContent')
        scroll.setWidget(side)
        column = QVBoxLayout(side)
        column.setContentsMargins(d.SPACE_L, d.SPACE_L, d.SPACE_L, d.SPACE_L)
        column.setSpacing(d.SPACE_S)
        head = QHBoxLayout()
        title = QLabel('Suggestions')
        font = title.font()
        font.setPointSize(d.TEXT_TITLE)
        font.setBold(True)
        title.setFont(font)
        head.addWidget(title, 1)
        hide = self.hide_button = QToolButton()
        hide.setText('Hide')
        hide.setCursor(Qt.PointingHandCursor)
        hide.clicked.connect(lambda: self.show_panel(False))
        head.addWidget(hide)
        column.addLayout(head)
        self.panel_caption = caption(PANEL_HINT)
        column.addWidget(self.panel_caption)
        self.suggestion_list = QVBoxLayout()
        self.suggestion_list.setSpacing(d.SPACE_S)
        column.addLayout(self.suggestion_list)
        self.suggestion_empty = caption('')
        column.addWidget(self.suggestion_empty)
        column.addStretch(1)

    def _steady_dock(self):
        """Controls keep their size between states: "Cleaning up…" is wider than
        "Clean up", and a tool button is a few pixels taller than a push button."""
        self.clean_button.setText('Cleaning up…')
        self.clean_button.ensurePolished()
        self.clean_button.setMinimumWidth(self.clean_button.sizeHint().width())
        self.clean_button.setText('Clean up')
        # The versions button keeps one width from "No versions" to "Version 20 of 20".
        self.version_menu.setText('Version 20 of 20')
        self.version_menu.ensurePolished()
        self.version_width = self.version_menu.sizeHint().width()
        self.version_menu.setFixedWidth(self.version_width)
        self.version_menu.setText('No versions')
        height = self.clean_button.sizeHint().height()
        for control in (self.purpose, self.purpose_menu, self.clean_button,
                        self.revert_button, self.version_menu):
            control.setFixedHeight(height)

    def _dismiss(self, version_id, index):
        # The ✕ goes away: the keyboard goes to the draft, so the next words land there
        # (to the Hide button when the panel has replaced the draft).
        window = self.window
        (window.editor if not window.stage.isHidden() else self.hide_button).setFocus()
        self.cleanup.dismiss(version_id, index)

    def can_press(self):
        """Clean up needs text, except before setup: then pressing it explains the setup."""
        config = self.cleanup.config()
        set_up = bool(config['base_url'] and config['model']) and self._has_key(config['base_url'])
        return self.cleanup.can_start() and (bool(self.window.editor.text()) or not set_up)

    def _has_key(self, url):
        """Whether the provider's key is saved. Read once per address, not per keystroke;
        Settings forgets the answer when it closes."""
        if getattr(self, 'key_checked_for', None) != url:
            try:
                self.key_saved = (bool(self.cleanup.credentials.get(url))
                                  or not self.cleanup.needs_key(url))
            except Exception:
                self.key_saved = False
            self.key_checked_for = url
        return self.key_saved

    # Purpose
    def _purpose_changed(self, text):
        if not self.updating:
            self.cleanup.set_purpose(text)

    def pick_purpose(self, text):
        self.updating = True
        self.purpose.setText(text)
        self.purpose.setCursorPosition(0)  # show its start, not its tail
        self.updating = False
        self.cleanup.set_purpose(text, remember=True)

    def _fill_purposes(self, menu):
        menu.clear()
        menu.addAction('General purpose (blank)', lambda: self.pick_purpose(''))
        menu.addSection('Presets')
        for preset in PRESETS:
            menu.addAction(preset, lambda p=preset: self.pick_purpose(p))
        recent = self.cleanup.recent_purposes()
        if recent:
            menu.addSection('Recent')
            for purpose in recent:
                menu.addAction(purpose, lambda p=purpose: self.pick_purpose(p))

    # Versions
    def _fill_versions(self, menu):
        menu.clear()
        versions = self.cleanup.versions()
        current = self.cleanup.current_index()
        menu.addAction('Versions of this draft (last 20 kept)').setEnabled(False)
        menu.addSeparator()
        if current:
            menu.addAction('Revert to the previous version',
                           lambda: self.window.perform(self.cleanup.revert))
            menu.addSeparator()
        if not versions:
            menu.addAction('Clean up saves a version first').setEnabled(False)
        for index in reversed(range(len(versions))):
            version = versions[index]
            parts = [f'Version {index + 1}' + (' (showing)' if index == current else ''),
                     version['label'], _time(version['created_at'])]
            text = ' · '.join(part for part in parts if part)
            menu.addAction(text, lambda i=index: self.window.perform(
                lambda: self.cleanup.show_version(i)))

    def _dismiss_banner(self):
        self.cleanup.problem = None
        self.window.editor.setFocus()
        self.refresh()

    def _banner_clicked(self):
        kind = self.cleanup.problem[0] if self.cleanup.problem else None
        self.cleanup.problem = None
        if kind == 'setup':
            self.window.show_settings()
        else:
            self.window.perform(self.cleanup.start)
        self.refresh()

    def show_panel(self, shown):
        window = self.window
        before = QApplication.focusWidget() or window.focusWidget()
        if window.stage.isHidden() or (shown and not window.panel_fits(window.width())):
            window.panel_swapped = shown  # narrow window: swap with the draft
        else:
            self.panel_wanted = shown
            self.cleanup.store.set_setting('suggestions_panel', '1' if shown else '0')
        window._apply_responsive_layout()
        if not shown and not window.stage.isHidden():
            window.editor.setFocus()  # back to the draft: typing goes there (a click on
            return                    # Hide never takes the keyboard from Suggestions)
        # A hidden button gives its focus to the next field, the title, where the next
        # key would replace it. Go to the draft instead, or the Suggestions button.
        now = QApplication.focusWidget() or window.focusWidget()
        if now is window.title_entry and before is not window.title_entry or (
                before is not None and before.isHidden()) or (
                before is not None and not before.isVisibleTo(window) and window.isVisible()):
            (window.editor if not window.stage.isHidden() else self.panel_button).setFocus()

    def refresh(self):
        c, cleanup, window = self.window.controller, self.cleanup, self.window
        if c.closed:
            return
        busy_here = bool(cleanup.busy and cleanup.busy['draft_id'] == c.draft.id)
        if self.purpose.text() != cleanup.purpose:
            self.updating = True
            self.purpose.setText(cleanup.purpose)
            self.purpose.setCursorPosition(0)
            self.updating = False
        self.clean_button.setText('Cleaning up…' if cleanup.busy else 'Clean up')
        self.clean_button.setEnabled(self.can_press())
        versions = cleanup.versions()
        current = cleanup.current_index()
        has_versions = bool(versions)
        self.version_menu.setText(
            f'Version {current + 1} of {len(versions)}' if has_versions else 'No versions')
        # Always there (greyed until a Clean up), so nothing in the row moves.
        self.revert_button.setVisible(not self.compact)
        self.version_menu.setVisible(True)
        self.revert_button.setEnabled(bool(current) and not busy_here)
        self.version_menu.setEnabled(has_versions and not busy_here)
        window.set_locked(busy_here)
        version_id, suggestions = cleanup.suggestions()
        count = versions[-1]['id'] if versions and 'id' in versions[-1] else len(versions)
        finished = (getattr(self, 'was_busy', False) and not cleanup.busy and not cleanup.problem
                    and count != getattr(self, 'version_count', count))
        if cleanup.busy and not getattr(self, 'was_busy', False) and window._notice_action is None:
            window.dismiss_notice()
        self.was_busy, self.version_count = bool(cleanup.busy), count
        if finished:
            window.show_notice('Clean up done. Its suggestions replace the earlier ones.'
                               if suggestions else 'Clean up done.')
        while self.suggestion_list.count():
            item = self.suggestion_list.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for index, text in suggestions:
            card = QFrame()
            card.setObjectName('suggestion')  # a note, not a button: only ✕ acts
            row = QHBoxLayout(card)
            row.setContentsMargins(d.SPACE_M, d.SPACE_S, d.SPACE_XS, d.SPACE_S)
            body = QLabel(text)
            body.setWordWrap(True)
            body.setTextFormat(Qt.PlainText)
            body.setTextInteractionFlags(Qt.TextSelectableByMouse)
            body.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
            row.addWidget(body, 1)
            dismiss = QToolButton()
            dismiss.setObjectName('flatBtn')
            dismiss.setText('✕')
            dismiss.setToolTip('Dismiss suggestion')
            dismiss.setAccessibleName('Dismiss suggestion')
            dismiss.setCursor(Qt.PointingHandCursor)
            dismiss.clicked.connect(lambda _=False, v=version_id, i=index: self._dismiss(v, i))
            row.addWidget(dismiss, 0, Qt.AlignTop)
            self.suggestion_list.addWidget(card)
        self.panel_button.setText(f'Suggestions  {len(suggestions)}')
        self.suggestion_empty.setVisible(not suggestions)
        self.suggestion_empty.setText(
            'Clean up adds suggestions here.' if version_id is None
            else 'All dismissed. A new clean up brings fresh ones.')
        problem = cleanup.problem
        self.banner.setVisible(bool(problem))
        if problem:
            kind, message = problem
            self.banner_text.setText(message + ('. Add one in Settings.' if kind == 'setup' else ''))
            self.banner_button.setText('Open Settings' if kind == 'setup' else 'Try again')
            self.banner.setProperty('error', kind != 'setup')
            self.banner.style().unpolish(self.banner)
            self.banner.style().polish(self.banner)
        window.render_status()


class SettingsDialog(QDialog):
    """Clean up provider, API key, purposes and the recording shortcut. Saves on close."""

    def __init__(self, window, cleanup):
        super().__init__(window)
        # Named main: an attribute called window would hide QWidget.window().
        self.main, self.cleanup = window, cleanup
        self.setWindowTitle('Settings')
        self.setMinimumWidth(520)
        config = cleanup.config()
        self.loaded_key = None
        self.address_shown = config['base_url']
        layout = QVBoxLayout(self)
        layout.setSpacing(d.SPACE_L)

        # Wrapped notes go in a plain column: a form row doesn't give them their full height.
        model_group = QGroupBox('Clean up model')
        column = QVBoxLayout(model_group)
        column.setSpacing(d.SPACE_S)
        column.addWidget(caption('Any service that speaks the OpenAI-style API, or Claude. Only '
                                 'the Clean up button sends text; dictation never leaves this '
                                 'computer.'))
        form = QFormLayout()
        form.setSpacing(d.SPACE_S)
        column.addLayout(form)
        self.names = [name for name, _url, _key in llm.PROVIDERS]
        self.provider = ChevronCombo()
        self.provider.addItems(self.names)
        self.provider.setCurrentIndex(self.names.index(config['provider'])
                                      if config['provider'] in self.names else len(self.names) - 1)
        form.addRow('Provider', self.provider)
        self.address = QLineEdit(config['base_url'])
        form.addRow('Address', self.address)
        self.key = QLineEdit()
        self.key.setEchoMode(QLineEdit.Password)
        self.key.setPlaceholderText('Loading…')
        form.addRow('API key', self.key)
        self.model = QLineEdit(config['model'])
        self.model.setPlaceholderText('Model name (see the examples below)')
        self.model.installEventFilter(self)
        self.model.textEdited.connect(lambda _t: setattr(self, 'model_suggested', False))
        form.addRow('Model', self.model)
        column.addWidget(caption('The key is kept in Windows Credential Manager, not in '
                                 'Dogspeak’s files. OpenRouter model names look like '
                                 'provider/model (openrouter.ai/models); Claude model names look '
                                 'like claude-opus-5-5 or claude-haiku-5-5.'))
        test_row = QHBoxLayout()
        self.test_result = caption('Free: checks the key and model without using tokens.')
        test_row.addWidget(self.test_result, 1)
        self.test_button = QPushButton('Test')
        self.test_button.setCursor(Qt.PointingHandCursor)
        self.test_button.clicked.connect(self.test)
        test_row.addWidget(self.test_button, 0, Qt.AlignTop)
        column.addLayout(test_row)
        layout.addWidget(model_group)

        shortcut_group = QGroupBox('Recording shortcut')
        shortcut = QFormLayout(shortcut_group)
        current = cleanup.store.get_setting('hotkey', hotkeys.DEFAULT) or hotkeys.DEFAULT
        self.shortcut = QKeySequenceEdit(QKeySequence(current))
        self.shortcut_before = self.shortcut.keySequence()
        self.shortcut.installEventFilter(self)
        for child in self.shortcut.findChildren(QLineEdit):
            child.installEventFilter(self)
        self.shortcut.setMaximumSequenceLength(1)
        self.shortcut.setClearButtonEnabled(True)
        reset = QPushButton('Default')
        reset.setCursor(Qt.PointingHandCursor)
        reset.clicked.connect(lambda: self.shortcut.setKeySequence(QKeySequence(hotkeys.DEFAULT)))
        row = QHBoxLayout()
        row.addWidget(self.shortcut, 1)
        row.addWidget(reset)
        shortcut.addRow('Record / stop', row)
        self.shortcut_note = caption('To change it, click the field and press the new keys. '
                                     'Works from any app. Enter stops a recording and Esc '
                                     'cancels it, while one is running.')
        shortcut.addRow(self.shortcut_note)
        layout.addWidget(shortcut_group)

        purposes = QGroupBox('Purpose list')
        purpose_row = QHBoxLayout(purposes)
        purpose_row.addWidget(caption('The menu shows the presets plus your last 5 typed '
                                      'purposes.'), 1)
        self.clear = QPushButton('Clear recent')
        self.clear.setCursor(Qt.PointingHandCursor)
        self.clear.setEnabled(bool(cleanup.recent_purposes()))
        self.clear.clicked.connect(lambda: (cleanup.clear_recent(), self.clear.setEnabled(False)))
        purpose_row.addWidget(self.clear, 0, Qt.AlignVCenter)
        layout.addWidget(purposes)

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(self.close)
        foot = QHBoxLayout()
        foot.addWidget(caption('Changes are saved when you close Settings.'), 1)
        foot.addWidget(buttons)
        layout.addLayout(foot)

        self.provider.currentIndexChanged.connect(self._provider_changed)
        self.address.textChanged.connect(self._address_changed)
        self._load_key(config['base_url'])

    def showEvent(self, event):
        super().showEvent(event)
        # Qt sizes a dialog without its wrapped notes; grow to what they need.
        needed = self.layout().heightForWidth(self.width())
        if needed > self.height():
            self.resize(self.width(), needed)

    def _load_key(self, url):
        def work():
            try:
                key = self.cleanup.credentials.get(url)
            except Exception:
                key = ''
            self.cleanup.dispatch(self._show_key, url, key)
        self.cleanup.spawn(work)

    def _show_key(self, url, key):
        if url == self.address.text().strip():
            self.loaded_key = key
            self.key.setText(key)
            self.key.setPlaceholderText('Paste the provider’s API key')
        return False

    def _provider_changed(self, index):
        _name, url, _needs = llm.PROVIDERS[index]
        if url:
            self.address.setText(url)
        suggested = llm.DEFAULT_MODELS.get(url)
        current = self.model.text().strip()
        if suggested and not current.startswith(suggested.split('-')[0] + '-'):
            self.model.setText(suggested)
            self.model_suggested = True  # typing replaces it (see eventFilter)

    def eventFilter(self, watched, event):
        field = getattr(self, 'shortcut', None)
        on_shortcut = field is not None and (watched is field or watched.parent() is field)
        if on_shortcut and event.type() == QEvent.Type.FocusIn:
            self.shortcut_before = self.shortcut.keySequence()
        if (on_shortcut and event.type() in (QEvent.Type.KeyPress, QEvent.Type.ShortcutOverride)
                and event.key() == Qt.Key_Escape):  # with or without Ctrl, Alt, Shift
            # Escape leaves, as everywhere else; it is never captured as the shortcut.
            if event.type() == QEvent.Type.KeyPress:
                self.shortcut.setKeySequence(self.shortcut_before)
                self.close()
            event.accept()
            return True
        if (on_shortcut and event.type() == QEvent.Type.KeyPress and not event.modifiers()
                and event.key() in (Qt.Key_Backspace, Qt.Key_Delete)):
            self.shortcut.clear()  # Backspace and Delete clear it; they are never the shortcut
            return True
        if (watched is self.model and event.type() == QEvent.Type.FocusIn
                and getattr(self, 'model_suggested', False)):
            QTimer.singleShot(0, self.model.selectAll)
        return super().eventFilter(watched, event)

    def _address_changed(self, text):
        url = text.strip()
        if url != self.address_shown:
            self.address_shown = url
            self.loaded_key = None
            self.key.setText('')
            self.key.setPlaceholderText('Loading…')
            self._load_key(url)

    def save(self):
        url = self.address.text().strip()
        self.cleanup.save_config(self.names[self.provider.currentIndex()], url, self.model.text())
        key = self.key.text().strip()
        if self.loaded_key is not None and key != self.loaded_key:
            self.cleanup.credentials.set(url, key)
            self.loaded_key = key

    def save_shortcut(self):
        text = self.shortcut.keySequence().toString(QKeySequence.PortableText)
        saved = self.cleanup.store.get_setting('hotkey', hotkeys.DEFAULT) or hotkeys.DEFAULT
        if not text or hotkeys.label(text) == saved:
            return None
        return self.main.apply_shortcut(hotkeys.label(text))

    def test(self):
        try:
            self.save()
        except Exception as exc:
            self._done(f'Could not save the key: {exc}', False)
            return
        if self.test_button.text() != 'Test':
            return  # already testing; the button stays enabled so it keeps the keyboard
        self.test_button.setText('Testing…')
        url, key, name = self.address.text().strip(), self.key.text().strip(), self.model.text()

        def work():
            try:
                lines = self.cleanup.client_factory(url, key, name).test()
                result = ('Connected · ' + ' · '.join(lines), True)
            except llm.LLMError as exc:
                result = (str(exc), False)
            except Exception as exc:
                result = (f'Test failed: {exc}', False)
            self.cleanup.dispatch(self._done, *result)
        self.cleanup.spawn(work)

    def _done(self, message, ok):
        self.test_button.setText('Test')
        self.test_result.setText(message)
        pal = d.palette(d.is_dark(self))
        self.test_result.setStyleSheet(f"color: {pal['local'] if ok else pal['danger']};")
        return False

    def done(self, result):
        problem = self.save_shortcut()
        try:
            self.save()
        except Exception as exc:
            self.cleanup.problem = ('failed', f'Could not save the API key: {exc}')
            self.cleanup.on_change()
        if problem:
            pal = d.palette(d.is_dark(self))
            self.shortcut_note.setText(problem)
            self.shortcut_note.setStyleSheet(f"color: {pal['danger']};")
            self.shortcut.setFocus()
            return  # stay open so the person can pick another shortcut
        self.main.cleanup_view.key_checked_for = None  # the key may have changed
        super().done(result)
