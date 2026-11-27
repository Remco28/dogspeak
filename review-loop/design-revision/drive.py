"""Drive Dogspeak's Windows window without a screen, from a list of steps, and save screenshots.

    python drive.py OUT_FOLDER "STEPS"

STEPS is either a file with one step per line, or the steps themselves in
quotes, separated by semicolons, for example "wait 2.5; shot start; click 300 57; shot after".

Each run starts Dogspeak fresh, does the steps in order, and quits. Speech
recognition, the microphone and Clean up's AI model are stand-ins, so nothing
leaves the computer and nothing needs a model. Steps, one per line (# starts a comment):

    shot NAME            save OUT_FOLDER/NAME.png, the whole 1366x800 screen
    click X Y            left-click at screen position X,Y (as seen in a shot)
    doubleclick X Y
    rightclick X Y
    hover X Y            point at X,Y; a tooltip, if any, appears in the next shot
    type TEXT            type TEXT where the keyboard focus is
    key KEYS             press keys, for example: Enter, Escape, Tab, ctrl+n, ctrl+shift+x, alt+down
    hotkey               press Dogspeak's recording shortcut, wherever you are (also: key with the
                         shortcut as set, for example key ctrl+alt+r)
    away                 switch to another app; Dogspeak's window stays open behind it
    back                 click back into Dogspeak's window
    clipboard            print what Ctrl+V would paste in another app right now
    say TEXT             what the stand-in recogniser hears in the next recording
    wait SECONDS         let time pass (the model loads in about 2 s; a transcript takes 1 s)
    resize W H           resize the window
    theme light|dark     start in light (default) or dark mode; must be the first step
    used                 start with a week of use behind it; must be the first step

A run prints one line per step and ends with "done".
"""
import json
import os
import shlex
import sys
import tempfile
import threading
import time
from pathlib import Path

SCREEN_W, SCREEN_H = 1366, 800
WINDOW_AT = (60, 30)

HERE = Path(__file__).resolve()
ROOT = next(p for p in HERE.parents if (p / 'dogspeak_app').is_dir())
sys.path.insert(0, str(ROOT))

_scratch = Path(tempfile.mkdtemp(prefix='dogspeak-drive-'))
_screen = _scratch / 'screen.json'
_screen.write_text(json.dumps({'screens': [{
    'name': 'Screen', 'x': 0, 'y': 0, 'width': SCREEN_W, 'height': SCREEN_H,
    'logicalDpi': 96, 'logicalBaseDpi': 96, 'dpr': 1}]}))
os.environ['QT_QPA_PLATFORM'] = f'offscreen:configfile={_screen}'
os.environ.setdefault('XDG_CACHE_HOME', str(_scratch / 'cache'))
os.environ['DOGSPEAK_DATA_DIR'] = str(_scratch / 'data')

from PySide6.QtCore import QPoint, Qt, QTimer  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QKeySequence, QPainter, QPalette, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMenu, QToolTip, QWidget  # noqa: E402

SAMPLES = [
    "um so I wanted to, uh, write a quick note to the team about moving the launch to Friday",
    "and also like we need someone to check the the release notes before then",
    "okay so basically the main thing is the sign-up page loads slowly on phones",
]


class Engine:
    """Stands in for the speech model: loads in 2 s, transcribes in 1 s."""
    heard = []

    def __init__(self, callback):
        self.callback = callback
        self.count = 0

    def start(self):
        self.callback({'type': 'loading'})
        threading.Timer(2.0, lambda: self.callback(
            {'type': 'ready', 'load_seconds': 2.0, 'pid': 1})).start()

    def transcribe(self, path, request_id):
        text = Engine.heard.pop(0) if Engine.heard else SAMPLES[self.count % len(SAMPLES)]
        self.count += 1
        threading.Timer(1.0, lambda: self.callback(
            {'type': 'result', 'id': request_id, 'path': str(path), 'text': text,
             'seconds': 1.0})).start()

    def close(self):
        pass


class Recorder:
    def __init__(self):
        self.running = False

    def start(self, path, target=None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_bytes(b'audio')
        self.running = True

    def stop(self):
        self.running = False
        return self.path

    def cancel(self):
        self.running = False
        if getattr(self, 'path', None):
            self.path.unlink(missing_ok=True)


class Hotkeys:
    available = True

    def __init__(self, _window=None):
        self.callback = self.session_callback = None
        self.session = ()

    def set_shortcut(self, text, callback):
        from dogspeak_app import hotkeys
        try:
            hotkeys.parse(text)  # refuses what Windows' RegisterHotKey would
        except ValueError as exc:
            return str(exc)
        self.text, self.callback = text, callback
        return None

    def set_session_keys(self, keys, callback):
        self.session, self.session_callback = tuple(keys), callback

    def close(self):
        self.session = ()


class Model:
    """Stands in for the Clean up model: takes 2 s, removes filler, adds suggestions."""

    def __init__(self, base_url, key, model):
        pass

    def clean_up(self, text, purpose):
        time.sleep(2)
        words = [w for w in text.replace(',', ' ,').split()
                 if w.lower().strip(',') not in {'um', 'uh', 'like', 'basically', 'okay', 'so'}]
        out, previous = [], None
        for word in words:
            if word.lower() != previous:
                out.append(word)
            previous = word.lower()
        tidy = ' '.join(out).replace(' ,', ',').strip(' ,')
        tidy = (tidy[:1].upper() + tidy[1:]).rstrip('.') + '.' if tidy else tidy
        return tidy, ['Say when the decision was made', 'Name who checks the release notes']

    def test(self):
        return ['Key accepted', 'Model found']


def pressed_keys(text):
    names = {'enter': Qt.Key_Return, 'return': Qt.Key_Return, 'escape': Qt.Key_Escape,
             'esc': Qt.Key_Escape, 'tab': Qt.Key_Tab, 'backtab': Qt.Key_Backtab,
             'space': Qt.Key_Space, 'backspace': Qt.Key_Backspace, 'delete': Qt.Key_Delete,
             'up': Qt.Key_Up, 'down': Qt.Key_Down, 'left': Qt.Key_Left, 'right': Qt.Key_Right,
             'home': Qt.Key_Home, 'end': Qt.Key_End, 'pageup': Qt.Key_PageUp,
             'pagedown': Qt.Key_PageDown}
    mods = {'ctrl': Qt.ControlModifier, 'shift': Qt.ShiftModifier, 'alt': Qt.AltModifier}
    *front, last = text.lower().split('+')
    modifier = Qt.NoModifier
    for name in front:
        modifier |= mods[name]
    if last in names:
        key = names[last]
    elif last.startswith('f') and last[1:].isdigit():
        key = Qt.Key(Qt.Key_F1 + int(last[1:]) - 1)
    elif last in (',', 'comma'):
        key = Qt.Key_Comma
    else:
        key = QKeySequence(last.upper())[0].key()
    return key, modifier


class Driver:
    def __init__(self, steps, out):
        self.steps, self.out = steps, out
        out.mkdir(parents=True, exist_ok=True)
        self.app = QApplication.instance() or QApplication(['Dogspeak'])
        self.hover_at = None
        self.failed = False

    def start(self, dark, used):
        from dogspeak_app import qt_app, paths
        from dogspeak_app import qt_design as d
        from dogspeak_app.cleanup import Cleanup
        from dogspeak_app.controller import Controller, background
        from dogspeak_app.storage import Store
        app = self.app
        app.setApplicationName('Dogspeak')
        app.setStyle('Fusion')
        palette = QPalette()
        if dark:
            for role, colour in [(QPalette.Window, '#202020'), (QPalette.WindowText, '#f0f0f0'),
                                 (QPalette.Base, '#2b2b2b'), (QPalette.Text, '#f0f0f0'),
                                 (QPalette.Button, '#2b2b2b'), (QPalette.ButtonText, '#f0f0f0')]:
                palette.setColor(role, QColor(colour))
        app.setPalette(palette)
        app.setStyleSheet(d.stylesheet(d.is_dark(app)))
        data = paths.data_dir()
        data.mkdir(parents=True, exist_ok=True)
        store = Store(data / 'dogspeak.sqlite3')
        keys = qt_app.MemoryKeyring()
        if used:
            self.seed(store, keys)
        self.recorder = Recorder()
        dispatcher = qt_app.Dispatcher()
        self.controller = Controller(store, Engine, self.recorder, data, dispatch=dispatcher,
                                     spawn=background, clock=time.monotonic)
        self.cleanup = Cleanup(self.controller, keys, client_factory=Model)
        self.hotkeys = None

        def make_hotkeys(window):
            self.hotkeys = Hotkeys(window)
            return self.hotkeys
        sources = [{'name': 'usb', 'description': 'Microphone (USB headset)'},
                   {'name': 'array', 'description': 'Microphone Array (Realtek Audio)'}]
        self.window = qt_app.ScratchpadWindow(self.controller, lambda: sources, self.cleanup,
                                              hotkeys_factory=make_hotkeys, tray=False)
        self.window.move(*WINDOW_AT)
        self.window.show()
        self.window.activateWindow()

    def seed(self, store, keys):
        """Three earlier drafts and Clean up set up with Claude, as after a week of use."""
        from dogspeak_app import llm
        name, url, _k = llm.PROVIDERS[1]
        store.set_setting('llm_provider', name)
        store.set_setting('llm_base_url', url)
        store.set_setting('llm_model', 'claude-sonnet-5-5')
        keys.set(url, 'sk-ant-test-key')
        drafts = [
            ('Prompt: summarise the meeting',
             'Summarise the attached meeting notes in five bullet points for the team.'),
            ('Reply to Sam about Friday',
             'Thanks Sam. Friday works for me if the release notes are checked by Thursday.'),
            ('Bug report for the sign-up page',
             'The sign-up page takes eight seconds to load on a phone.\n\n'
             'It happens on mobile data, not on wifi.')]
        for title, text in drafts:
            draft = store.create_draft(title)
            store.save_draft(draft.id, text, title)
            time.sleep(0.01)
        rough = ('um so the sign-up page is like really slow on phones, it takes eight '
                 'seconds\n\nand uh it only happens on mobile data I think not on wifi')
        store.add_version(draft.id, rough, 'Original')
        store.add_version(draft.id, drafts[-1][1], 'Clean up',
                          ['Say which phones you tried', 'Add how often it happens'])
        store.set_setting('last_draft', draft.id)

    # Steps
    def run(self):
        dark = used = False
        while self.steps and self.steps[0][1][0] in ('theme', 'used'):
            _n, words = self.steps.pop(0)
            if words[0] == 'theme':
                dark = words[1:] == ['dark']
            else:
                used = True
        self.start(dark, used)
        QTimer.singleShot(300, self.next)
        self.app.exec()
        return 1 if self.failed else 0

    def next(self):
        if not self.steps:
            print('done', flush=True)
            self.quit()
            return
        number, words = self.steps.pop(0)
        delay = 150
        if words[0].lower() == 'wait':
            try:
                delay = float(words[1]) * 1000
            except (IndexError, ValueError):
                pass
        # Schedule the next step first: a click that opens a confirmation box
        # waits inside the click until the box closes.
        QTimer.singleShot(int(delay), self.next)
        print(f'{number}: {" ".join(words)}', flush=True)
        if words[0].lower() not in ('away', 'wait', 'shot'):
            self.give_back_focus()
        try:
            self.do(words)
        except Exception as exc:
            print(f'   could not do step {number}: {exc}', flush=True)

    def do(self, words):
        verb, args = words[0].lower(), words[1:]
        if verb == 'shot':
            self.screenshot(self.out / f'{args[0]}.png')
        elif verb in ('click', 'doubleclick', 'rightclick', 'hover'):
            x, y = int(args[0]), int(args[1])
            if verb == 'hover':
                self.hover(x, y)
            else:
                self.click(x, y, verb)
        elif verb == 'type':
            target = self.key_target()
            QTest.keyClicks(target, ' '.join(args))
        elif verb == 'key':
            key, modifier = pressed_keys(args[0])
            shortcut = getattr(self.hotkeys, 'text', None)
            if shortcut and self.hotkeys.callback and pressed_keys(shortcut.replace(' ', '')) == (key, modifier):
                self.hotkeys.callback()  # Windows hands the global shortcut to Dogspeak first
            else:
                QTest.keyClick(self.key_target(), key, modifier)
        elif verb == 'hotkey':
            if self.hotkeys and self.hotkeys.callback:
                self.hotkeys.callback()
        elif verb == 'away':
            self.away = True
            self.controller.focused = lambda: False
        elif verb == 'back':
            self.away = False
            self.controller.focused = lambda: self.window.isVisible()
            self.window.activateWindow()
        elif verb == 'clipboard':
            text = QGuiApplication.clipboard().text()
            print(f'   clipboard: {text!r}', flush=True)
        elif verb == 'say':
            Engine.heard.append(' '.join(args))
        elif verb == 'wait':
            return float(args[0]) * 1000
        elif verb == 'resize':
            self.window.resize(int(args[0]), int(args[1]))
        else:
            raise ValueError(f'unknown step "{verb}"')
        return None

    def quit(self):
        try:
            self.window.shutdown()
            if not self.controller.closed:
                self.controller.spawn = lambda fn: fn()
                self.controller.dispatch = lambda fn, *a: fn(*a)
                self.controller.close()
        finally:
            os._exit(1 if self.failed else 0)

    # Windows on the screen, bottom first
    def windows(self):
        found = [w for w in QApplication.topLevelWidgets() if w.isVisible() and w.isWindow()]

        def layer(w):
            if w is self.window:
                return 0
            if w.windowType() in (Qt.ToolTip,):
                return 4
            if isinstance(w, QMenu) or w.windowType() == Qt.Popup:
                return 3
            if w.windowFlags() & Qt.WindowStaysOnTopHint:
                return 2
            if w is QApplication.activeModalWidget():
                return 1.5
            return 1
        return sorted(found, key=layer)

    def screenshot(self, path):
        self.app.processEvents()
        canvas = QPixmap(SCREEN_W, SCREEN_H)
        canvas.fill(QColor('#5a6b7d'))
        painter = QPainter(canvas)
        for w in self.windows():
            painter.drawPixmap(w.geometry().topLeft(), w.grab())
        painter.end()
        canvas.save(str(path))

    def hit(self, x, y):
        point = QPoint(x, y)
        for w in reversed(self.windows()):
            if (w.geometry().contains(point) and w.windowType() != Qt.ToolTip
                    and not w.windowFlags() & Qt.WindowTransparentForInput):
                local = point - w.geometry().topLeft()
                child = w.childAt(local) or w
                return child, child.mapFrom(w, local) if child is not w else local
        return None, None

    def click(self, x, y, verb):
        QToolTip.hideText()
        target, at = self.hit(x, y)
        if target is None:
            return
        if verb == 'click' and self.pick_from_list(x, y):
            return
        modal = QApplication.activeModalWidget()
        if modal is not None and target is not None and target.window() is not modal:
            print('   (an open dialog blocks clicks outside it)', flush=True)
            return
        button = Qt.RightButton if verb == 'rightclick' else Qt.LeftButton
        if verb == 'doubleclick':
            QTest.mouseDClick(target, button, Qt.NoModifier, at)
        elif verb == 'rightclick':
            QTest.mousePress(target, button, Qt.NoModifier, at)
            QTest.mouseRelease(target, button, Qt.NoModifier, at)
            from PySide6.QtGui import QContextMenuEvent
            QApplication.sendEvent(target, QContextMenuEvent(
                QContextMenuEvent.Mouse, at, target.mapToGlobal(at)))
        else:
            QTest.mouseClick(target, button, Qt.NoModifier, at)

    def pick_from_list(self, x, y):
        """A click on an open drop-down list picks the row under it, as on Windows.
        (Sending the click itself fails headless: the row goes away mid-click.)"""
        from PySide6.QtWidgets import QAbstractItemView, QComboBox
        popup = QApplication.activePopupWidget()
        if popup is None or isinstance(popup, QMenu):
            return False
        combo = popup.parentWidget()
        while combo is not None and not isinstance(combo, QComboBox):
            combo = combo.parentWidget()
        view = popup.findChild(QAbstractItemView)
        if combo is None or view is None:
            return False
        point = view.viewport().mapFromGlobal(QPoint(x, y))
        index = view.indexAt(point)
        if index.isValid():
            combo.setCurrentIndex(index.row())
        combo.hidePopup()
        return True

    def hover(self, x, y):
        target, at = self.hit(x, y)
        QTest.mouseMove(target or self.window, at or QPoint(0, 0))
        widget = target
        while widget is not None and not widget.toolTip():
            widget = widget.parentWidget()
        if widget is not None:
            QToolTip.showText(QPoint(x + 12, y + 18), widget.toolTip(), widget)
        else:
            QToolTip.hideText()

    def give_back_focus(self):
        if self.controller.focused is not None and getattr(self, 'away', False):
            return
        if not (QApplication.activePopupWidget() or QApplication.activeModalWidget()
                or QApplication.activeWindow()):
            top = [w for w in self.windows() if w.windowType() not in (Qt.ToolTip, Qt.Popup)
                   and not (w.windowFlags() & (Qt.WindowStaysOnTopHint
                                               | Qt.WindowTransparentForInput))]
            (top[-1] if top else self.window).activateWindow()
            self.app.processEvents()

    def key_target(self):
        if not (QApplication.activePopupWidget() or QApplication.activeModalWidget()
                or QApplication.activeWindow()):
            # A closed popup leaves no active window here; Windows gives it back to
            # the window underneath, so do the same.
            top = [w for w in self.windows() if w.windowType() not in (Qt.ToolTip, Qt.Popup)
                   and not (w.windowFlags() & Qt.WindowStaysOnTopHint)]
            (top[-1] if top else self.window).activateWindow()
            self.app.processEvents()
        popup = QApplication.activePopupWidget()
        if popup is not None:
            from PySide6.QtWidgets import QComboBox
            combo = popup.parentWidget()
            while combo is not None and not isinstance(combo, QComboBox):
                combo = combo.parentWidget()
            if combo is not None:
                return combo.view()  # an open drop-down list takes the keys
            return popup.focusWidget() or popup
        modal = QApplication.activeModalWidget()
        if modal is not None:
            return modal.focusWidget() or modal
        # The top window that takes keys: a dialog if one is open, else the main window.
        for w in reversed(self.windows()):
            if w.windowType() in (Qt.ToolTip, Qt.Popup) or w.windowFlags() & (
                    Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus):
                continue
            return w.focusWidget() or w
        return QApplication.focusWidget() or self.window


def read_steps(given):
    steps = []
    path = Path(given)
    lines = (path.read_text(encoding='utf-8').splitlines() if ';' not in given and '\n' not in given and path.is_file()
             else given.replace(';', '\n').splitlines())
    for number, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        verb, _, rest = line.partition(' ')
        if verb.lower() in ('type', 'say'):
            steps.append((number, [verb, rest]))
        else:
            steps.append((number, shlex.split(line)))
    return steps


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(Driver(read_steps(sys.argv[2]), Path(sys.argv[1])).run())
