"""The Qt window (Windows frontend), headless. Needs PySide6 from the dev group."""
import os
import tempfile
import threading
import unittest
import uuid
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

try:
    from PySide6.QtCore import QEvent, Qt, QTimer
    from PySide6.QtGui import QGuiApplication, QKeyEvent
    from PySide6.QtWidgets import QApplication
except ImportError:  # pragma: no cover - setup.sh installs without dev dependencies
    QApplication = None


class FakeEngine:
    def __init__(self, callback):
        self.callback = callback
        self.jobs = []
        self.closed = False

    def start(self):
        self.callback({'type': 'loading'})

    def transcribe(self, path, request_id):
        self.jobs.append((Path(path), request_id))

    def close(self):
        self.closed = True

    def emit(self, kind, **values):
        self.callback({'type': kind, **values})


class FakeRecorder:
    def __init__(self):
        self.running = False
        self.starts = []

    def start(self, path, target=None):
        self.path = Path(path)
        self.path.write_bytes(b'test audio')
        self.starts.append((self.path, target))
        self.running = True

    def stop(self):
        self.running = False
        return self.path

    def cancel(self):
        self.running = False


class FakeHotkeys:
    available = True

    def __init__(self, window=None, refuse=()):
        self.refuse = set(refuse)
        self.shortcut = None
        self.callback = None
        self.session = ()
        self.session_callback = None
        self.closed = False

    def set_shortcut(self, text, callback):
        if text in self.refuse:
            return f'{text} is already used by another app; choose another in Settings'
        self.shortcut, self.callback = text, callback
        return None

    def set_session_keys(self, keys, callback):
        self.session, self.session_callback = tuple(keys), callback

    def close(self):
        self.closed = True
        self.session = ()


class FakeKeyring:
    def __init__(self):
        self.keys = {}

    def get(self, address):
        return self.keys.get(address, '')

    def set(self, address, key):
        self.keys[address] = key

    def clear(self, address):
        self.keys.pop(address, None)


class FakeClient:
    result = ('Clean text.', ['Say who it is for'])

    def __init__(self, base_url, key, model):
        self.args = (base_url, key, model)

    def clean_up(self, text, purpose):
        return self.result

    def test(self):
        return ['Key accepted', 'Model found']


@unittest.skipIf(QApplication is None, 'PySide6 is not installed (uv sync installs it)')
class QtWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from dogspeak_app import qt_app
        from dogspeak_app.cleanup import Cleanup
        from dogspeak_app.controller import Controller
        from dogspeak_app.storage import Store
        self.qt_app = qt_app
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = Store(self.root / 'test.sqlite3')
        self.recorder = FakeRecorder()
        self.controller = Controller(self.store, FakeEngine, self.recorder, self.root,
                                     dispatch=lambda fn, *args: fn(*args), spawn=lambda fn: fn())
        self.engine = self.controller.engine
        self.keyring = FakeKeyring()
        self.cleanup = Cleanup(self.controller, self.keyring, client_factory=FakeClient)
        self.hotkeys = FakeHotkeys()
        self.window = qt_app.ScratchpadWindow(
            self.controller, lambda: [{'name': 'mic-1', 'description': 'USB microphone'}],
            self.cleanup, hotkeys_factory=lambda _w: self.hotkeys, tray=False)
        self.addCleanup(self._close)
        self.controller.focused = lambda: True

    def _close(self):
        self.window.shutdown()
        if not self.controller.closed:
            self.controller.close()
        self.window.deleteLater()
        self.window.pill.deleteLater()

    def ready(self):
        self.engine.emit('ready', load_seconds=0.1, pid=1)

    def record_and_transcribe(self, text):
        c = self.controller
        self.assertTrue(self.window.toggle_recording())
        c.stop_recording()
        _path, request_id = self.engine.jobs[-1]
        self.engine.emit('result', id=request_id, path='x.wav', text=text, seconds=0.1)

    def test_starts_loading_then_ready_with_the_shortcut_in_the_status(self):
        self.assertEqual(self.hotkeys.shortcut, 'Ctrl+Alt+R')
        self.assertIn('Loading', self.window.status_label.text())
        self.assertFalse(self.window.record_button.isEnabled())
        self.ready()
        self.assertEqual(self.window.status_label.text(), 'Ready · Ctrl+Alt+R')
        self.assertTrue(self.window.record_button.isEnabled())
        self.assertEqual(self.window.microphone.itemText(1), 'USB microphone')

    def test_status_changes_are_logged_once_each_without_transcripts(self):
        with self.assertLogs('dogspeak', 'INFO') as logged:
            self.ready()
            self.window.render_status()
            self.controller.tick()
            self.window.show()
            self.window.last_edit = float('-inf')
            self.record_and_transcribe('a private sentence')
        self.assertIn('INFO:dogspeak:status ready: Ready · Ctrl+Alt+R', logged.output)
        self.assertEqual(len([line for line in logged.output if 'status ready: Ready' in line]), 2)
        self.assertFalse(any('private sentence' in line for line in logged.output))

    def test_recording_shows_the_pill_and_holds_enter_and_esc_until_done(self):
        self.window.show()
        self.ready()
        self.controller.focused = lambda: False  # recording for another app
        self.window.editor.setPlainText('Hello world')
        self.window.editor.moveCursor(self.window.editor.textCursor().MoveOperation.End)
        self.window.last_edit = float('-inf')  # not typing
        self.window.toggle_recording()
        self.assertEqual(self.window.record_button.text(), '■  Stop')
        self.assertTrue(self.window.pill.isVisible())
        self.assertEqual(self.window.pill.state, 'recording')
        self.assertEqual(self.window.pill.hint, 'Enter stops · Esc cancels')
        self.assertEqual(self.hotkeys.session, ('stop', 'cancel'))
        self.hotkeys.session_callback('stop')  # Enter, pressed in another app
        self.assertEqual(self.hotkeys.session, ('cancel',))
        _path, request_id = self.engine.jobs[-1]
        self.engine.emit('result', id=request_id, path='x.wav', text='and more', seconds=0.1)
        self.assertEqual(self.window.editor.text(), 'Hello world\n\nand more')
        self.assertEqual(self.window.pill.state, 'saved')
        self.assertEqual(self.hotkeys.session, ())
        self.assertEqual(self.store.get_draft(self.controller.draft.id).content,
                         'Hello world\n\nand more')

    def test_transcript_goes_after_the_word_the_cursor_is_in_and_is_one_undo_step(self):
        self.window.show()
        self.ready()
        editor = self.window.editor
        editor.setPlainText('Fix the 🐛 parser today')
        self.window._changed()
        cursor = editor.textCursor()
        cursor.setPosition(len('Fix the 🐛 par'.encode('utf-16-le')) // 2)
        editor.setTextCursor(cursor)
        self.window.last_edit = float('-inf')
        self.record_and_transcribe('quickly')
        self.assertEqual(editor.text(), 'Fix the 🐛 parser quickly today')
        editor.undo()
        self.assertEqual(editor.text(), 'Fix the 🐛 parser today')

    def test_recording_started_from_another_app_goes_to_the_end_and_the_clipboard(self):
        self.ready()
        self.window.editor.setPlainText('First line')
        self.window._changed()
        self.controller.focused = lambda: False
        self.record_and_transcribe('From elsewhere.')
        self.assertEqual(self.window.editor.text(), 'First line\n\nFrom elsewhere.')
        self.assertEqual(QGuiApplication.clipboard().text(), 'From elsewhere.')
        self.assertEqual(self.window.pill.hint, 'Copied · paste with Ctrl+V · also in the draft')

    def test_result_waits_while_typing(self):
        self.window.show()
        self.ready()
        self.window.last_edit = self.controller.clock()
        self.record_and_transcribe('later')
        self.assertIn('pause typing', self.window.status_label.text())
        self.assertEqual(self.window.editor.text(), '')
        self.window.last_edit = float('-inf')
        request_id = next(iter(self.controller.held))
        self.controller._event(self.controller.held[request_id])
        self.assertEqual(self.window.editor.text(), 'later')

    def test_escape_in_the_window_cancels_a_recording(self):
        self.ready()
        self.window.toggle_recording()
        event = QKeyEvent(QEvent.KeyPress, Qt.Key_Escape, Qt.NoModifier)
        QApplication.sendEvent(self.window.editor, event)
        self.assertIsNone(self.controller.recording_job)
        self.assertEqual(self.controller.outcome, 'cancelled')
        self.assertFalse(self.window.pill.isVisible(), 'the window is in front: no pill')

    def test_the_pill_stays_away_while_dogspeak_is_in_front(self):
        """The status strip already says it; the pill is for dictating into other apps."""
        self.ready()
        self.window.toggle_recording()
        self.assertFalse(self.window.pill.isVisible())
        self.controller.focused = lambda: False
        self.controller.tick()
        self.assertTrue(self.window.pill.isVisible())

    def test_refused_shortcut_from_another_app_explains_on_the_pill(self):
        self.window.toggle_recording()  # still loading
        self.assertEqual(self.window.pill.title, 'Dogspeak is loading…')
        self.ready()
        self.assertEqual(self.window.pill.title, 'Dogspeak is ready')

    def test_move_lines_swaps_paragraphs_and_keeps_the_blank_line(self):
        editor = self.window.editor
        editor.setPlainText('one\n\ntwo\nthree')
        editor.moveCursor(editor.textCursor().MoveOperation.Start)
        editor.move_lines(True)
        self.assertEqual(editor.text(), 'two\nthree\n\none')
        self.assertEqual(editor.textCursor().blockNumber(), 3)
        editor.move_lines(False)
        self.assertEqual(editor.text(), 'one\n\ntwo\nthree')

    def test_drafts_keep_their_own_undo_and_can_be_deleted(self):
        first = self.controller.draft.id
        self.window.editor.insertPlainText('first draft')
        self.controller.new_draft()
        self.assertEqual(self.window.editor.text(), '')
        self.window.editor.insertPlainText('second')
        self.controller.open_draft(first)
        self.assertEqual(self.window.editor.text(), 'first draft')
        self.window.editor.undo()
        self.assertEqual(self.window.editor.text(), '')
        dialog = self.window.show_drafts()
        self.assertEqual(dialog.rows.count(), 2)
        dialog.reject()
        self.assertTrue(self.window.delete_draft(first))
        self.assertNotEqual(self.controller.draft.id, first)
        self.assertEqual(self.window.editor.text(), 'second')

    def test_clean_up_replaces_text_as_one_undo_step_and_shows_suggestions(self):
        self.store.set_setting('llm_model', 'some/model')
        self.keyring.set('https://openrouter.ai/api/v1', 'sk-test')
        self.window.editor.setPlainText('um so fix the thing')
        self.window._changed()
        self.assertTrue(self.cleanup.start())
        self.assertEqual(self.window.editor.text(), 'Clean text.')
        self.assertEqual(self.window.cleanup_view.panel_button.text(), 'Suggestions  1')
        self.assertEqual(self.window.cleanup_view.version_menu.text(), 'Version 2 of 2')
        self.window.editor.undo()
        self.assertEqual(self.window.editor.text(), 'um so fix the thing')

    def test_clean_up_without_a_key_shows_the_setup_banner(self):
        self.store.set_setting('llm_model', 'some/model')
        self.window.editor.setPlainText('text')
        self.window._changed()
        self.cleanup.start()
        self.assertFalse(self.window.cleanup_view.banner.isHidden())
        self.assertIn('API key', self.window.cleanup_view.banner_text.text())
        self.assertEqual(self.window.cleanup_view.banner_button.text(), 'Open Settings')

    def test_copy_and_clear_keeps_a_titled_draft_and_starts_a_new_one(self):
        w, c = self.window, self.controller
        w.title_entry.setText('Login bug')
        w._changed(title=True)
        w.editor.setPlainText('line one\nline two')
        w._changed()
        kept = c.draft.id
        self.assertTrue(w.actions_by_name['copy-clear'].isEnabled())
        w.actions_by_name['copy-clear'].trigger()
        self.assertEqual(QGuiApplication.clipboard().text(), 'line one\nline two')
        self.assertNotEqual(c.draft.id, kept)
        self.assertEqual(w.editor.text(), '')
        self.assertEqual(w.title_entry.text(), '', 'a fresh, untitled draft')
        self.assertEqual(w.notice_text.text(), 'Copied. “Login bug” stays in Drafts.')
        self.assertFalse(w.actions_by_name['copy-clear'].isEnabled(), 'nothing left to clear')
        note = self.store.get_draft(kept)
        self.assertEqual((note.title, note.content), ('Login bug', 'line one\nline two'))
        fresh = c.draft.id
        w.notice_button.click()  # Undo: back to the note, and the empty draft goes
        self.assertEqual(c.draft.id, kept)
        self.assertEqual(w.editor.text(), 'line one\nline two')
        self.assertTrue(w.notice.isHidden())
        self.assertNotIn(fresh, [d.id for d in self.store.list_drafts()])

    def test_copy_and_clear_deletes_an_untitled_draft(self):
        w, c = self.window, self.controller
        w.editor.setPlainText('a prompt')
        w._changed()
        thrown = c.draft.id
        w.actions_by_name['copy-clear'].trigger()
        self.assertEqual(QGuiApplication.clipboard().text(), 'a prompt')
        self.assertEqual(w.editor.text(), '')
        self.assertEqual(w.notice_text.text(), 'Copied and cleared.')
        drafts = self.store.list_drafts()
        self.assertEqual([d.id for d in drafts], [c.draft.id], 'only the fresh draft is left')
        self.assertNotEqual(c.draft.id, thrown)
        w.notice_button.click()  # Undo puts the text back
        self.assertEqual(w.editor.text(), 'a prompt')
        self.assertEqual(len(self.store.list_drafts()), 1)

    def test_blank_drafts_do_not_pile_up(self):
        w, c = self.window, self.controller
        first = c.draft.id
        w.actions_by_name['new-draft'].trigger()
        self.assertEqual(c.draft.id, first, 'New on a blank draft keeps it')
        w.editor.setPlainText('real words')
        w._changed()
        w.actions_by_name['new-draft'].trigger()
        blank = c.draft.id
        w.open_draft(first)
        self.assertNotIn(blank, [d.id for d in self.store.list_drafts()], 'left blank, tidied')
        self.assertEqual(len(self.store.list_drafts()), 1)

    def test_drop_blank_drafts_keeps_the_open_one_and_real_writing(self):
        c = self.controller
        titled = self.store.create_draft('Plans')
        self.store.create_draft()
        written = self.store.create_draft()
        self.store.save_draft(written.id, 'words')
        c.drop_blank_drafts()
        left = {d.id for d in self.store.list_drafts()}
        self.assertEqual(left, {c.draft.id, titled.id, written.id})

    def test_delete_this_draft_from_the_menu(self):
        from PySide6.QtWidgets import QMessageBox
        w, c = self.window, self.controller
        self.assertIn('Delete this draft…', [a.text() for a in w.menu_button.menu().actions()])
        w.editor.setPlainText('gone soon')
        w._changed()
        doomed = c.draft.id
        QTimer.singleShot(0, lambda: next(
            b for b in QApplication.activeModalWidget().buttons()
            if b.text() == 'Delete').click())
        box = w.ask_delete_open_draft()
        self.assertIsInstance(box, QMessageBox)
        self.assertNotIn(doomed, [d.id for d in self.store.list_drafts()])
        self.assertEqual(w.editor.text(), '')

    def test_clear_leaves_the_clipboard_and_typing_removes_the_undo(self):
        w = self.window
        QGuiApplication.clipboard().setText('something else')
        w.editor.setPlainText('draft text')
        w._changed()
        w.actions_by_name['clear'].trigger()
        self.assertEqual(w.editor.text(), '')
        self.assertEqual(w.notice_text.text(), 'Cleared')
        self.assertEqual(QGuiApplication.clipboard().text(), 'something else')
        w.editor.insertPlainText('new')
        self.assertTrue(w.notice.isHidden(), 'Undo only applies to the text it cleared')

    def test_copy_and_clear_keeps_the_text_if_the_clipboard_disagrees(self):
        w = self.window
        w.editor.setPlainText('keep me')
        w._changed()
        w._read_clipboard = lambda: 'not what was copied'
        self.assertFalse(w.copy_and_clear())
        self.assertEqual(w.editor.text(), 'keep me')
        self.assertEqual(w.notice_text.text(), 'Clipboard could not be verified. Text kept.')
        self.assertTrue(w.notice_button.isHidden())

    def test_clearing_is_unavailable_while_recording_or_cleaning_up(self):
        w = self.window
        w.editor.setPlainText('busy draft')
        w._changed()
        self.ready()
        w.toggle_recording()
        self.assertFalse(w.actions_by_name['copy-clear'].isEnabled())
        self.assertFalse(w.copy_clear_button.isEnabled())
        self.assertFalse(w.clear_text())
        self.assertEqual(w.editor.text(), 'busy draft')
        self.controller.cancel_recording()
        self.assertTrue(w.actions_by_name['clear'].isEnabled())

    def test_open_and_settings_keep_a_maximized_window_maximized(self):
        w = self.window
        w.showMaximized()
        for dialog in (w.show_drafts(), w.show_settings()):
            self.assertTrue(w.windowState() & Qt.WindowMaximized, 'Frank saw Open un-maximize it')
            dialog.reject()
        w.showMinimized()
        w.show_window()
        self.assertFalse(w.windowState() & Qt.WindowMinimized)
        self.assertTrue(w.windowState() & Qt.WindowMaximized, 'restored to maximized, as it was')

    def test_keys_in_dialogs_reach_the_filter_without_error(self):
        # Dialogs once kept the main window in self.window, hiding QWidget.window().
        for dialog in (self.window.show_settings(), self.window.show_drafts()):
            event = QKeyEvent(QEvent.KeyPress, Qt.Key_Escape, Qt.NoModifier)
            self.assertFalse(self.window.eventFilter(dialog, event))
            self.assertIs(dialog.window(), dialog)
            dialog.reject()

    def test_suggestions_button_shows_and_hides_the_panel(self):
        view = self.window.cleanup_view
        self.assertFalse(view.panel.isHidden())
        view.panel_button.click()
        self.assertTrue(view.panel.isHidden())
        self.assertEqual(self.store.get_setting('suggestions_panel'), '0')
        view.panel_button.click()
        self.assertFalse(view.panel.isHidden())

    def test_hiding_the_suggestions_does_not_hand_the_keyboard_to_the_title(self):
        """The next key would replace the title (round 1 of the design review)."""
        self.window.show()
        self.window.title_entry.setText('Bug report')
        from PySide6.QtWidgets import QToolButton
        view = self.window.cleanup_view
        hide = next(b for b in view.panel.findChildren(QToolButton) if b.text() == 'Hide')
        self.window.activateWindow()
        QApplication.processEvents()
        hide.setFocus()
        QApplication.processEvents()
        hide.click()
        QApplication.processEvents()
        self.assertTrue(view.panel.isHidden())
        self.assertIsNot(self.window.focusWidget(), self.window.title_entry)

    def test_a_new_draft_has_an_empty_title_with_a_hint_saying_what_it_is(self):
        self.assertEqual(self.window.title_entry.text(), '')
        self.assertEqual(self.window.title_entry.placeholderText(), 'Draft title')
        self.window.title_entry.textEdited.emit('Monday')
        self.window.title_entry.setText('Monday')
        self.window.title_entry.textEdited.emit('Monday')
        self.controller.flush()
        self.assertEqual(self.store.get_draft(self.controller.draft.id).title, 'Monday')

    def test_an_empty_draft_greys_out_copy_and_clean_up(self):
        self.ready()
        w = self.window
        self.assertFalse(w.copy_all_button.isEnabled())
        self.assertTrue(w.cleanup_view.clean_button.isEnabled(),
                        'before setup, pressing Clean up explains the setup')
        self.cleanup.save_config('Claude (Anthropic)', 'https://api.anthropic.com', 'claude-x')
        w._update_clear_actions()
        self.assertTrue(w.cleanup_view.clean_button.isEnabled(), 'no key yet: still explains')
        self.keyring.set('https://api.anthropic.com', 'sk-test')
        w.cleanup_view.key_checked_for = None
        w._update_clear_actions()
        self.assertFalse(w.cleanup_view.clean_button.isEnabled())
        w.editor.setPlainText('Some words')
        self.assertTrue(w.copy_all_button.isEnabled())
        self.assertTrue(w.cleanup_view.clean_button.isEnabled())

    def test_tab_leaves_the_draft_and_ctrl_tab_types_a_tab(self):
        self.window.show()
        editor = self.window.editor
        editor.setFocus()
        QApplication.sendEvent(editor, QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.ControlModifier))
        self.assertEqual(editor.text(), '\t')
        self.assertTrue(editor.tabChangesFocus())

    def test_menu_undo_cannot_touch_a_draft_that_clean_up_has_locked(self):
        w = self.window
        w.editor.setPlainText('')
        w.editor.insertPlainText('typed')
        self.assertTrue(w.actions_by_name['undo'].isEnabled())
        w.set_locked(True)
        self.assertFalse(w.actions_by_name['undo'].isEnabled())
        w.actions_by_name['undo'].trigger()
        self.assertEqual(w.editor.text(), 'typed')
        w.set_locked(False)

    def test_cancelling_with_dogspeak_in_front_says_so_in_the_window(self):
        self.ready()
        self.window.toggle_recording()
        self.controller.cancel_recording()
        self.controller.tick()
        self.assertFalse(self.window.notice.isHidden())
        self.assertEqual(self.window.notice_text.text(), 'Recording cancelled.')

    def test_an_unplugged_microphone_stays_chosen_and_comes_back(self):
        w, c = self.window, self.controller
        mic = {'name': 'mic-1', 'description': 'USB microphone'}
        other = {'name': 'mic-2', 'description': 'Headset'}
        w.microphone.activated.emit(1)  # the person picks it
        self.assertEqual(self.store.get_setting('microphone'), 'mic-1')
        w._set_sources([other])  # unplugged
        self.assertEqual(w.microphone.currentIndex(), 0)
        self.assertEqual(c.source, 'mic-1', 'still the choice; recording uses the default')
        self.assertEqual(self.store.get_setting('microphone'), 'mic-1')
        self.assertIn('unplugged', w.microphone.toolTip())
        w._set_sources([other, mic])  # plugged back in
        self.assertEqual(w.microphone.currentText(), 'USB microphone')
        self.assertEqual(w.microphone.toolTip(), 'Microphone: USB microphone')

    def test_a_device_change_lists_the_microphones_again(self):
        from PySide6.QtTest import QTest
        w = self.window
        listed = [[{'name': 'mic-1', 'description': 'USB microphone'}]]
        w._sources_provider = lambda: listed[0]
        listed[0] = listed[0] + [{'name': 'mic-2', 'description': 'Headset'}]
        w.device_timer.setInterval(1)
        w.device_timer.start()  # what a device-change message does
        QTest.qWait(30)
        self.assertEqual(w.sources, [None, 'mic-1', 'mic-2'])
        self.assertEqual(w.microphone.itemText(2), 'Headset')

    def test_a_failed_listing_keeps_the_list(self):
        w = self.window
        w._sources_provider = lambda: 1 / 0
        w.refresh_sources()
        self.assertEqual(w.sources, [None, 'mic-1'])

    def test_the_watcher_starts_a_listing_and_stops_with_the_window(self):
        calls, stopped = [], []

        def watcher(on_change):
            calls.append(on_change)
            return lambda: stopped.append(True)
        w = self.qt_app.ScratchpadWindow(
            self.controller, lambda: [], self.cleanup,
            hotkeys_factory=lambda _w: self.hotkeys, tray=False, sources_watcher=watcher)
        calls[0]()
        self.assertTrue(w.device_timer.isActive())
        w.shutdown()
        self.assertEqual(stopped, [True])
        w.deleteLater()
        w.pill.deleteLater()

    def test_windows_device_messages_are_recognised(self):
        from ctypes import addressof, wintypes
        from dogspeak_app.qt_app import _is_device_change
        msg = wintypes.MSG()
        msg.message, msg.wParam = 0x0219, 0x0007  # WM_DEVICECHANGE, DBT_DEVNODES_CHANGED
        self.assertTrue(_is_device_change(addressof(msg)))
        msg.wParam = 0x0018  # DBT_CONFIGCHANGED: not about devices coming or going
        self.assertFalse(_is_device_change(addressof(msg)))
        msg.message = 0x0200  # a mouse move
        self.assertFalse(_is_device_change(addressof(msg)))
        from PySide6.QtCore import QByteArray
        from dogspeak_app.qt_app import _is_windows_message
        self.assertTrue(_is_windows_message(QByteArray(b'windows_generic_MSG')))
        self.assertFalse(_is_windows_message(QByteArray(b'xcb_generic_event_t')))

    def test_the_microphone_tooltip_names_the_chosen_microphone(self):
        self.window.microphone.setCurrentIndex(1)
        self.assertEqual(self.window.microphone.toolTip(), 'Microphone: USB microphone')

    def test_the_ready_status_opens_settings_at_the_shortcut(self):
        self.ready()
        w = self.window
        self.assertTrue(w.status_label.property('link'))
        from PySide6.QtCore import QPointF
        from PySide6.QtGui import QMouseEvent
        event = QMouseEvent(QEvent.MouseButtonRelease, QPointF(5, 5), QPointF(5, 5),
                            Qt.LeftButton, Qt.NoButton, Qt.NoModifier)
        self.assertTrue(w.eventFilter(w.status_label, event))
        self.assertIsNotNone(w.settings_dialog)
        w.settings_dialog.reject()

    def test_the_setup_banner_can_be_dismissed(self):
        view = self.window.cleanup_view
        self.window.editor.setPlainText('text')
        self.cleanup.start()
        self.assertFalse(view.banner.isHidden())
        view._dismiss_banner()
        self.assertTrue(view.banner.isHidden())

    def test_the_suggestions_button_and_panel_agree_at_every_width(self):
        view = self.window.cleanup_view
        for width in (1040, 740, 700, 683, 640, 500):
            self.window.resize(width, 700)
            self.window._apply_responsive_layout(width)
            for _ in range(2):
                view.panel_button.click()
                with self.subTest(width=width):
                    self.assertEqual(view.panel_button.isChecked(), not view.panel.isHidden())

    def test_a_button_that_greys_out_hands_the_keyboard_to_the_draft(self):
        """The one rule (design review round 3): never to the next box, such as Purpose."""
        w = self.window
        w.show()
        w.activateWindow()
        self.ready()
        w.record_button.setFocus()
        QApplication.processEvents()
        w.record_button.setEnabled(False)
        for _ in range(3):
            QApplication.processEvents()
        self.assertIs(w.focusWidget(), w.editor)
        w.record_button.setEnabled(True)

    def test_escape_in_the_shortcut_field_leaves_settings_and_keeps_the_shortcut(self):
        dialog = self.window.show_settings()
        dialog.shortcut.setFocus()
        QApplication.processEvents()
        QApplication.sendEvent(dialog.shortcut, QKeyEvent(QEvent.KeyPress, Qt.Key_Escape, Qt.NoModifier))
        QApplication.processEvents()
        self.assertEqual(dialog.shortcut.keySequence().toString(), 'Ctrl+Alt+R')
        self.assertFalse(dialog.isVisible())
        self.assertEqual(self.hotkeys.shortcut, 'Ctrl+Alt+R')

    def test_a_cancelled_clean_up_does_not_say_done(self):
        view = self.window.cleanup_view
        self.cleanup.save_config('Claude (Anthropic)', 'https://api.anthropic.com', 'claude-x')
        self.keyring.set('https://api.anthropic.com', 'sk-test')
        self.window.editor.setPlainText('um some words')
        self.window._changed()
        self.cleanup.spawn = lambda fn: None  # the request never returns
        self.assertTrue(self.cleanup.start())
        self.cleanup.cancel()
        self.assertNotIn('Clean up done', self.window.notice_text.text() if not
                         self.window.notice.isHidden() else '')
        self.assertTrue(view.version_menu.isVisibleTo(self.window) or view.compact)

    def test_the_status_links_to_settings_only_when_it_says_ready(self):
        self.ready()
        self.assertTrue(self.window.status_label.property('link'))
        self.controller.message = 'No speech detected'
        self.window.render_status()
        self.assertFalse(self.window.status_label.property('link'))

    def test_alt_down_moves_lines_only_in_the_draft(self):
        action = self.window.actions_by_name['move-line-down']
        self.assertEqual(action.shortcutContext(), Qt.WidgetShortcut)
        self.assertIn(action, self.window.editor.actions())
        self.assertNotIn(action, self.window.actions())

    def test_hide_in_a_narrow_window_gives_the_keyboard_back_to_the_draft(self):
        from PySide6.QtWidgets import QToolButton
        w, view = self.window, self.window.cleanup_view
        w.show()
        w.activateWindow()
        w.resize(500, 700)
        w._apply_responsive_layout(500)
        view.panel_button.click()  # the panel replaces the draft
        hide = next(b for b in view.panel.findChildren(QToolButton) if b.text() == 'Hide')
        hide.setFocus()
        QApplication.processEvents()
        hide.click()
        for _ in range(3):
            QApplication.processEvents()
        self.assertFalse(w.stage.isHidden())
        self.assertIs(w.focusWidget(), w.editor)

    def test_hide_by_mouse_in_a_narrow_window_gives_the_keyboard_to_the_draft(self):
        """A click on Hide does not take the keyboard from the Suggestions button."""
        w, view = self.window, self.window.cleanup_view
        w.show()
        w.activateWindow()
        w.resize(500, 700)
        w._apply_responsive_layout(500)
        view.panel_button.click()
        view.panel_button.setFocus()
        QApplication.processEvents()
        view.show_panel(False)  # what Hide does
        for _ in range(3):
            QApplication.processEvents()
        self.assertIs(w.focusWidget(), w.editor)

    def test_an_empty_draft_without_a_key_asks_for_the_key(self):
        self.cleanup.save_config('Claude (Anthropic)', 'https://api.anthropic.com', 'claude-x')
        self.assertFalse(self.cleanup.start())
        self.assertEqual(self.cleanup.problem, ('setup', 'Clean up needs an API key'))

    def test_empty_drafts_list_last(self):
        from dogspeak_app.qt_app import DraftsDialog
        self.window.editor.setPlainText('Real words')
        self.window._changed()
        self.controller.new_draft()  # empty, and the newest
        dialog = DraftsDialog(self.window)
        first = dialog.rows.itemWidget(dialog.rows.item(0))
        from PySide6.QtWidgets import QLabel
        self.assertIn('Real words', ' '.join(l.text() for l in first.findChildren(QLabel)))
        dialog.reject()

    def test_drafts_drops_down_under_its_button(self):
        w = self.window
        w.show()
        w.resize(1000, 700)
        w._apply_responsive_layout(1000)
        QApplication.processEvents()
        dialog = w.show_drafts()
        self.assertEqual(dialog.windowType(), Qt.Popup)
        under = w.open_button.mapToGlobal(w.open_button.rect().bottomLeft())
        self.assertEqual(dialog.x(), under.x())
        self.assertGreater(dialog.y(), under.y())
        self.assertLessEqual(dialog.geometry().right(), w.geometry().right())
        dialog.reject()

    def test_drafts_rows_fit_after_the_list_narrows(self):
        """On Windows the rows kept a wider first layout, hiding Delete (Frank, 200%)."""
        from PySide6.QtTest import QTest
        self.window.editor.setPlainText('A long prompt that runs on well past the width of the list')
        self.window._changed()
        self.window.show()
        dialog = self.window.show_drafts()
        dialog.resize(900, dialog.height())
        QApplication.processEvents()
        dialog.resize(440, dialog.height())
        QTest.qWait(50)
        row = dialog.rows.itemWidget(dialog.rows.item(0))
        delete = row.parts[1]
        self.assertLessEqual(row.geometry().right(), dialog.rows.viewport().width())
        self.assertLessEqual(delete.mapTo(dialog.rows.viewport(), delete.rect().topRight()).x(),
                             dialog.rows.viewport().width())
        dialog.reject()

    def test_drafts_list_stays_inside_a_narrow_window(self):
        w = self.window
        w.show()
        w.resize(400, 700)
        w._apply_responsive_layout(400)
        QApplication.processEvents()
        dialog = w.show_drafts()
        self.assertGreaterEqual(dialog.x(), w.geometry().left())
        self.assertLessEqual(dialog.geometry().right(), w.geometry().right())
        dialog.reject()

    def test_deleting_from_the_drafts_list_asks_in_the_row(self):
        from dogspeak_app.qt_app import ASK_DELETE
        first = self.controller.draft.id
        self.window.editor.setPlainText('Keep me')
        self.window._changed()
        self.controller.new_draft()
        self.window.editor.setPlainText('Delete me')
        self.window._changed()
        dialog = self.window.show_drafts()
        item = next(dialog.rows.item(i) for i in range(dialog.rows.count())
                    if dialog.rows.item(i).data(Qt.UserRole) != first)
        preview, delete, keep, sure = dialog.rows.itemWidget(item).parts
        delete.click()
        self.assertEqual(preview.full, ASK_DELETE)
        self.assertFalse(sure.isHidden())
        QApplication.sendEvent(dialog, QKeyEvent(QEvent.KeyPress, Qt.Key_Escape, Qt.NoModifier))
        self.assertTrue(sure.isHidden(), 'Escape backs out of the question, not the list')
        self.assertEqual(preview.full, 'Delete me')
        self.assertEqual(dialog.rows.count(), 2)
        delete.click()
        sure.click()
        self.assertEqual(dialog.rows.count(), 1)
        self.assertEqual([dr.id for dr in self.store.list_drafts()], [first])
        dialog.reject()

    def test_copy_all_says_it_copied(self):
        self.window.editor.setPlainText('Some words')
        self.window._changed()
        self.window.actions_by_name['copy-all'].trigger()
        self.assertEqual(QGuiApplication.clipboard().text(), 'Some words')
        self.assertIn('Copied', self.window.notice_text.text())

    def test_backspace_clears_the_shortcut_field_instead_of_becoming_the_shortcut(self):
        dialog = self.window.show_settings()
        QApplication.sendEvent(dialog.shortcut, QKeyEvent(QEvent.KeyPress, Qt.Key_Backspace, Qt.NoModifier))
        self.assertEqual(dialog.shortcut.keySequence().toString(), '')
        dialog.shortcut.setKeySequence(dialog.shortcut_before)
        dialog.reject()

    def test_undo_and_redo_are_in_the_main_menu(self):
        names = [a.text() for a in self.window.menu_button.menu().actions()]
        self.assertIn('Undo', names)
        self.assertIn('Redo', names)
        editor = self.window.editor
        editor.setPlainText('')
        editor.insertPlainText('kept')
        self.window.actions_by_name['undo'].trigger()
        self.assertEqual(editor.text(), '')

    def test_half_a_laptop_screen_keeps_the_draft_and_a_narrower_panel(self):
        view = self.window.cleanup_view
        self.window.resize(683, 700)
        self.window._apply_responsive_layout(683)
        self.assertFalse(view.panel.isHidden())
        self.assertFalse(self.window.stage.isHidden())
        self.assertEqual(view.panel.width() if view.panel.width() else view.panel.maximumWidth(), 240)

    def test_a_narrow_window_swaps_the_suggestions_with_the_draft(self):
        """Side by side, both would be cut off below the draft's minimum width."""
        view = self.window.cleanup_view
        self.window.resize(500, 600)
        self.window._apply_responsive_layout(500)
        self.assertTrue(view.panel.isHidden())
        self.assertFalse(self.window.stage.isHidden())
        self.assertFalse(view.panel_button.isChecked())
        view.panel_button.click()
        self.assertFalse(view.panel.isHidden())
        self.assertTrue(self.window.stage.isHidden())
        view.panel_button.click()
        self.assertTrue(view.panel.isHidden())
        self.assertFalse(self.window.stage.isHidden())
        self.assertEqual(self.store.get_setting('suggestions_panel', '1'), '1',
                         'swapping in a narrow window keeps the saved choice')
        self.window.resize(1040, 700)
        self.window._apply_responsive_layout(1040)
        self.assertFalse(view.panel.isHidden())

    def test_settings_saves_the_key_and_refuses_a_taken_shortcut(self):
        from PySide6.QtGui import QKeySequence
        self.hotkeys.refuse = {'Ctrl+Alt+P'}
        dialog = self.window.show_settings()
        dialog.key.setText('sk-new')
        dialog.model.setText('anthropic/claude-haiku')
        dialog.shortcut.setKeySequence(QKeySequence('Ctrl+Alt+P'))
        dialog.done(0)
        self.assertTrue(dialog.isVisible(), 'a refused shortcut keeps Settings open')
        self.assertIn('already used', dialog.shortcut_note.text())
        self.assertEqual(self.hotkeys.shortcut, 'Ctrl+Alt+R')
        dialog.shortcut.setKeySequence(QKeySequence('Ctrl+Alt+D'))
        dialog.done(0)
        self.assertFalse(dialog.isVisible())
        self.assertEqual(self.hotkeys.shortcut, 'Ctrl+Alt+D')
        self.assertEqual(self.store.get_setting('hotkey'), 'Ctrl+Alt+D')
        self.assertEqual(self.keyring.get('https://openrouter.ai/api/v1'), 'sk-new')
        self.assertEqual(self.store.get_setting('llm_model'), 'anthropic/claude-haiku')
        self.ready()
        self.assertEqual(self.window.status_label.text(), 'Ready · Ctrl+Alt+D')

    def test_closing_the_window_hides_it_and_quit_stops_the_engine(self):
        self.window.show()
        self.window.close()
        self.assertFalse(self.window.isVisible())
        self.assertFalse(self.controller.closed)
        self.window.editor.setPlainText('keep me')
        self.window._changed()
        quits = []
        self.window._closed = lambda: quits.append(True)
        self.window.quit_session()
        self.assertTrue(self.controller.closed)
        self.assertTrue(self.engine.closed)
        self.assertEqual(quits, [True])

    def test_hero_strip_surfaces_loading_on_air_cap_and_external_llm(self):
        w = self.window
        self.controller.focused = lambda: False  # the pill checks below are for other apps
        # Model loading shows the WARMING UP lamp and the meter
        self.assertEqual(w.state_lamp.text(), 'WARMING UP')
        self.assertNotEqual(w.tape_meter.mode, 'hidden')
        self.assertEqual(w.tape_meter.mode, 'loading')

        # Ready shifts to STANDBY with the per-take limit and blanks the meter
        self.ready()
        self.assertEqual(w.state_lamp.text(), 'STANDBY')
        self.assertEqual(w.timer_label.text(), 'Up to 1:55 per take')
        self.assertEqual(w.tape_meter.mode, 'hidden')

        # Recording shows ON AIR lamp, M:SS / 1:55 readout and filled tape meter
        now = [100.0]
        self.controller.clock = lambda: now[0]
        w.toggle_recording()
        now[0] = 152.0
        w.render_status()
        self.assertEqual(w.state_lamp.text(), '● ON AIR')
        self.assertEqual(w.timer_label.text(), '0:52 / 1:55')
        self.assertEqual(w.tape_meter.mode, 'recording')
        self.assertIn('0:52 / 1:55', w.pill.title)
        self.assertIsNotNone(w.pill.progress)

        # Near the 1:55 cap (>= 95 s) warns clearly in both hero strip and pill
        now[0] = 202.0
        w.render_status()
        self.assertIn('13s LEFT', w.state_lamp.text())
        self.assertEqual(w.timer_label.text(), '1:42 / 1:55')
        self.assertEqual(w.tape_meter.mode, 'nearcap')
        self.assertTrue(w.pill.warn)
        self.controller.cancel_recording()

        # External Clean up lights up EXTERNAL badge
        self.store.set_setting('llm_model', 'some/model')
        self.keyring.set('https://openrouter.ai/api/v1', 'sk-test')
        w.editor.setPlainText('draft text')
        w._changed()
        self.cleanup.busy = {
            'draft_id': self.controller.draft.id,
            'sent': 'draft text',
            'purpose': '',
            'config': self.cleanup.config(),
            'started_at': 0.0,
        }
        w.render_status()
        self.assertEqual(w.state_lamp.text(), '↗ EXTERNAL · OPENROUTER')
        self.assertEqual(w.tape_meter.mode, 'llm')
        self.cleanup.busy = None

    def test_the_dock_uses_two_rows_at_every_width(self):
        """One row never fits within the dock's maximum width (design review round 2)."""
        w = self.window
        w.cleanup_view.show_panel(False)
        w.resize(1300, 700)
        w._apply_responsive_layout(1300)
        self.assertFalse(w.dock_row2_widget.isHidden())
        w.resize(450, 700)
        w._apply_responsive_layout(450)
        self.assertFalse(w.dock_row2_widget.isHidden())
        self.assertLessEqual(w.minimumWidth(), 450)


@unittest.skipIf(QApplication is None, 'PySide6 is not installed (uv sync installs it)')
class SingleInstanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_second_launch_hands_its_command_to_the_first(self):
        import subprocess
        import sys
        from dogspeak_app.qt_app import SingleInstance
        name = f'dogspeak-test-{uuid.uuid4().hex[:8]}'
        first = SingleInstance(name)
        self.assertFalse(first.send({'action': 'show'}, timeout=200))
        self.assertTrue(first.listen())
        self.addCleanup(first.close)
        received = []
        first.on_command = received.append
        # A real second process, as when dogspeak.cmd runs while Dogspeak is open.
        second = subprocess.Popen([sys.executable, '-c', (
            'import sys; from PySide6.QtCore import QCoreApplication; '
            'from dogspeak_app.qt_app import SingleInstance; app = QCoreApplication([]); '
            f'sys.exit(0 if SingleInstance({name!r}).send('
            '{"action": "import-audio", "path": "C:\\\\clip.wav"}, timeout=5000) else 3)')],
            cwd=str(Path(__file__).resolve().parents[1]))
        for _ in range(1000):
            self.app.processEvents()
            if received and second.poll() is not None:
                break
            threading.Event().wait(0.01)
        self.assertEqual(second.wait(timeout=10), 0)
        self.assertEqual(received, [{'action': 'import-audio', 'path': 'C:\\clip.wav'}])

    def test_many_hand_offs_all_arrive(self):
        """Windows named pipes lost 3-10 of 20 lines before the first instance answered."""
        import subprocess
        import sys
        from dogspeak_app.qt_app import SingleInstance
        name = f'dogspeak-test-{uuid.uuid4().hex[:8]}'
        first = SingleInstance(name)
        self.assertTrue(first.listen())
        self.addCleanup(first.close)
        received = []
        first.on_command = received.append
        script = ('import sys; from PySide6.QtCore import QCoreApplication; '
                  'from dogspeak_app.qt_app import SingleInstance; app = QCoreApplication([]); '
                  f'sys.exit(0 if SingleInstance({name!r}).send('
                  '{"action": "show", "n": int(sys.argv[1])}, timeout=5000) else 3)')
        root = str(Path(__file__).resolve().parents[1])
        for n in range(10):
            second = subprocess.Popen([sys.executable, '-c', script, str(n)], cwd=root)
            while second.poll() is None:
                self.app.processEvents()
                threading.Event().wait(0.005)
            self.assertEqual(second.returncode, 0)
            for _ in range(50):
                self.app.processEvents()
        self.assertEqual([c['n'] for c in received], list(range(10)))

    def test_running_the_module_starts_the_app(self):
        """The Start menu shortcut and dogspeak.cmd run `-m dogspeak_app.qt_app`.
        Without the __main__ block that imports the module and quits, silently."""
        import subprocess
        import sys
        result = subprocess.run([sys.executable, '-m', 'dogspeak_app.qt_app', '--help'],
                                capture_output=True, text=True, timeout=60,
                                cwd=str(Path(__file__).resolve().parents[1]))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('--toggle-recording', result.stdout)


if __name__ == '__main__':
    unittest.main()
