"""Selection gestures, terminal progress and fragmented controls."""
import os
import unittest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import shelldeck_vt_screen as vt
try:
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtWidgets import QApplication, QWidget
    from shelldeck_terminal_grid import TerminalGridView
except ImportError:
    QApplication = None


@unittest.skipUnless(vt.is_available(), 'pyte not installed')
class ProgressTests(unittest.TestCase):
    def test_cr_erase_fragmented_controls_and_intentional_repeats(self):
        model = vt.VtScreen(rows=8, cols=50)
        model.feed(b'Receiving objects: 10%\rReceiving objects: 50%\r')
        model.feed(b'\x1b[')
        model.feed(b'2KReceiving objects: 100%\r\nrepeat\r\nrepeat\r\n')
        model.feed(b'\xc3')
        model.feed(b'\xa4\bZ')
        self.assertEqual([line.rstrip() for line in model.display()[:4]],
                         ['Receiving objects: 100%', 'repeat', 'repeat', 'Z'])
        self.assertEqual(model.cursor['y'], 3)


@unittest.skipUnless(QApplication is not None and vt.is_available(), 'Qt/pyte not installed')
class NativeGridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.host = QWidget()
        self.host.shell_type = 'shelldeck'
        self.view = TerminalGridView(parent=self.host, rows=5, cols=30)
        self.addCleanup(self.host.close)
        self.events = []
        self.view.dataReady.connect(lambda data: self.events.append(bytes(data)))

    def event(self, row, col, modifiers=None):
        view = self.view
        class MouseEvent:
            def position(self): return QPointF((col + .5) * view._cell_w, (row + .5) * view._cell_h)
            def button(self): return Qt.MouseButton.LeftButton
            def buttons(self): return Qt.MouseButton.LeftButton
            def modifiers(self): return modifiers or Qt.KeyboardModifier.NoModifier
            def accept(self): pass
        return MouseEvent()

    def test_reedline_select_drag_and_copy_without_mouse_report(self):
        v = self.view
        v.feed(b'alpha\r\nbeta\r\n\x1b[?9696h\x1b[?2004h\x1b[?1000h\x1b[?1006h')
        v.mousePressEvent(self.event(0, 0))
        v.mouseMoveEvent(self.event(1, 3))
        v.mouseReleaseEvent(self.event(1, 3))
        self.assertEqual(v.selected_text(), 'alpha\nbeta')
        v.copy_selection()
        self.assertEqual(self.app.clipboard().text(), 'alpha\nbeta')
        self.assertEqual(self.events, [])
        click = self.event(2, 1, Qt.KeyboardModifier.ControlModifier)
        v.mousePressEvent(click)
        v.mouseReleaseEvent(click)
        self.assertEqual(self.events, [b'\x1b[<0;2;3M'])

    def test_cursor_shortcut_routes_bash_without_stealing_normal_mouse(self):
        self.host.shell_type = 'bash'
        self.view.feed(b'abcdef')
        calls = []
        self.host.move_bash_grid_cursor = lambda model, row, col: calls.append((row, col)) or True
        normal = self.event(0, 2)
        self.view.mousePressEvent(normal)
        self.view.mouseReleaseEvent(normal)
        self.assertEqual(calls, [])
        # The same Qt modifier means Ctrl on Linux/Windows and Cmd on Mac.
        click = self.event(0, 3, Qt.KeyboardModifier.ControlModifier)
        self.view.mousePressEvent(click)
        self.view.mouseReleaseEvent(click)
        self.assertEqual(calls, [(0, 3)])
        self.assertEqual(self.events, [])
        self.assertFalse(self.view.has_selection())

    def test_double_and_triple_click(self):
        v = self.view
        v.feed(b'alpha beta')
        event = self.event(0, 7)
        v.mouseDoubleClickEvent(event)
        v.mouseReleaseEvent(event)
        self.assertEqual(v.selected_text(), 'beta')
        v.mousePressEvent(event)
        v.mouseReleaseEvent(event)
        self.assertEqual(v.selected_text(), 'alpha beta')

    def test_unicode_selection_matches_visible_spans_and_logical_copy(self):
        v = self.view
        v.feed('A日本Z سلام دنیا X')
        # The second half of 日 must select the entire wide character.
        v.mouseDoubleClickEvent(self.event(0, 2))
        v.mouseReleaseEvent(self.event(0, 2))
        self.assertEqual(v.selected_text(), '日')
        self.assertTrue(v._is_selected(1, 0))
        self.assertTrue(v._is_selected(2, 0))
        self.assertFalse(v._is_selected(3, 0))
        v.clear_selection()
        v._double_click = None
        # Select a visually reordered phrase as a whole, not unrelated letters.
        v.mousePressEvent(self.event(0, 14))
        v.mouseMoveEvent(self.event(0, 9))
        self.assertEqual(v._normalized_selection(), ((0, 7), (0, 15)))
        v.mouseReleaseEvent(self.event(0, 9))
        self.assertEqual(v.selected_text(), 'سلام دنیا')
        v.copy_selection()
        self.assertEqual(self.app.clipboard().text(), 'سلام دنیا')
        self.assertEqual(self.events, [])

    def test_wide_selection_into_scrollback_stays_logical(self):
        v = self.view
        v.feed('A日Z')
        v.mousePressEvent(self.event(0, 2))
        v.mouseMoveEvent(self.event(0, 3))
        self.assertEqual(v.selected_text(), '日Z')
        v.feed('\r\nsecond\r\nthird\r\nfourth\r\nfifth\r\nsixth')
        self.assertEqual(v.selected_text(), '日Z')
        self.assertEqual(self.events, [])

    def test_cross_history_and_soft_wrap(self):
        v = self.view
        cols = v.model().cols
        v.feed(('A' * cols + 'B\r\n' + '\r\n'.join('line'+str(i) for i in range(9))).encode())
        v.select_all_history()
        self.assertIn('A' * cols + 'B\nline0', v.selected_text())
        self.assertIn('line8', v.selected_text())
        frozen = v.selected_text()
        v.feed(b'\r\nnew output')
        self.assertEqual(v.selected_text(), frozen)

    def test_normal_screen_application_with_bracketed_paste_keeps_mouse(self):
        v = self.view
        v.feed(b'\x1b[?2004h\x1b[?1000h\x1b[?1006h')
        event = self.event(0, 0)
        v.mousePressEvent(event)
        v.mouseReleaseEvent(event)
        self.assertEqual(self.events, [b'\x1b[<0;1;1M', b'\x1b[<0;1;1m'])

    def test_foreground_tui_keeps_mouse(self):
        v = self.view
        v.feed(b'\x1b[?1049h\x1b[?1000h\x1b[?1006h\x1b[?2004h')
        event = self.event(0, 0)
        v.mousePressEvent(event)
        v.mouseReleaseEvent(event)
        self.assertEqual(self.events, [b'\x1b[<0;1;1M', b'\x1b[<0;1;1m'])

    def test_progress_line_does_not_force_whole_grid_repaint(self):
        v = self.view
        requests = []
        v.update = lambda *args: requests.append(args)
        v.feed(b'Progress 10%')
        requests.clear()
        v.feed(b'\r\x1b[2KProgress 100%')
        self.assertTrue(requests)
        self.assertTrue(all(len(args) == 4 for args in requests))
        self.assertEqual(v.model().display()[0].rstrip(), 'Progress 100%')


if __name__ == '__main__':
    unittest.main()
