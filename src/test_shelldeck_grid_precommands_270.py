"""Echte Bash-/PTY-Readline-Integration (nicht nur execute_command)."""
import ast
import os
import shutil
import signal
import time
import unittest
from pathlib import Path
from types import MethodType, SimpleNamespace

from shelldeck_prompt import create_bash_prompt_rc


@unittest.skipUnless(os.name == "posix" and shutil.which("bash"),
                     "PTY-/Bash-Regression erfordert Linux/macOS mit Bash")
class GridBashPrecommands(unittest.TestCase):
    def setUp(self):
        import pty
        self.directory, rc = create_bash_prompt_rc({"prompt": "#86EFAC", "environment": "#67E8F9"})
        self.prefix = Path(rc).with_name("grid_precommand")
        self.pid, self.master = pty.fork()
        if self.pid == 0:
            try:
                os.environ["TERM"] = "xterm-256color"
                os.execl(shutil.which("bash"), "bash", "--noprofile", "--rcfile", rc, "-i")
            except BaseException:
                os._exit(127)
        self._unread = b""
        self.wait_for_prompt()

    def tearDown(self):
        try:
            os.kill(self.pid, signal.SIGKILL)
        except (ProcessLookupError, AttributeError):
            pass
        try:
            os.waitpid(self.pid, 0)
        except ChildProcessError:
            pass
        os.close(self.master)
        self.directory.cleanup()

    def wait_for(self, marker, *, timeout=5.0):
        import select
        end = time.monotonic() + timeout
        result = self._unread
        self._unread = b""
        while time.monotonic() < end:
            if marker in result:
                index = result.index(marker) + len(marker)
                self._unread = result[index:]
                return result[:index]
            ready, _, _ = select.select([self.master], [], [], max(0.0, end-time.monotonic()))
            if not ready:
                continue
            try:
                data = os.read(self.master, 16384)
            except OSError as exc:
                raise AssertionError(f"Shell/PTY beendet: {exc}; Ausgabe {result!r}") from exc
            result += data
        self.fail(f"Zeitueberschreitung bei {marker!r}; Ausgabe: {result!r}")

    def wait_for_prompt(self):
        # Der farbige Session-Prompt endet unabhaengig vom root/$-Zeichen
        # in dem vom ShellDeck-RC vorgegebenen ANSI-Reset.
        return self.wait_for(b" \x1b[0m")

    def send(self, value, *, output):
        os.write(self.master, value.encode("utf-8") + b"\r")
        # Nach dem Vorbefehl zeichnet Readline den Editierbereich erneut.
        # Dieser *Zwischen*-Prompt ist noch keine abgeschlossene Ausfuehrung.
        # Erst nach eindeutiger Befehlsausgabe auf den Schluss-Prompt warten.
        body = self.wait_for(output)
        return body + self.wait_for_prompt()

    def verify_readline_point(self, line, origin, target, *, expected='moved'):
        """Verify the actual buffer and point, not Readline's redisplay bytes.

        An inserted character may be drawn with CSI ICH (e.g. ESC[1@X)
        instead of retransmitting the unchanged suffix. A fresh acknowledgement
        from the Bash hook proves both the complete text and current position.
        """
        from shelldeck_bash_click import CLICK_KEY, encode_click_request
        request = self.prefix.with_name('grid_bash_click')
        ack = request.with_name(request.name + '_ack')
        ack.write_bytes(b'')
        request.write_bytes(encode_click_request(line, origin, target))
        os.write(self.master, CLICK_KEY)
        deadline = time.monotonic() + 2
        result = ack.read_text()
        while not result and time.monotonic() < deadline:
            time.sleep(.01)
            result = ack.read_text()
        self.assertEqual(result, expected)
        self.assertEqual(request.stat().st_size, 0)

    def test_click_moves_real_readline_point_without_executing(self):
        from shelldeck_bash_click import CLICK_KEY, encode_click_request, posix_readline_idle
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        line = "printf '%s\\n' ABCDEF"
        os.write(self.master, line.encode())
        self.wait_for(line.encode())
        deadline = time.monotonic() + 2
        while not posix_readline_idle(self.pid, self.master) and time.monotonic() < deadline:
            time.sleep(.01)
        self.assertTrue(posix_readline_idle(self.pid, self.master))
        request = self.prefix.with_name('grid_bash_click')
        request.write_bytes(encode_click_request(line, len(line), line.index("D")))
        os.write(self.master, CLICK_KEY)
        deadline = time.monotonic() + 2
        while request.stat().st_size and time.monotonic() < deadline:
            time.sleep(.01)
        self.assertEqual(request.stat().st_size, 0)
        os.write(self.master, b'X\r')
        self.wait_for(b'ABCXDEF\r\n')

    def test_click_unicode_readline_exact_position_and_length(self):
        from shelldeck_bash_click import CLICK_KEY, encode_click_request, posix_readline_idle
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        line = "printf '%s\\n' 日本語ÄBC"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        request = self.prefix.with_name('grid_bash_click')
        ack = request.with_name(request.name + '_ack')
        target = line.index('B')
        # Incorrect character count must fail even with identical line and point.
        valid = encode_click_request(line, len(line), target)
        invalid = valid.replace(f'\n{len(line)}\n'.encode(), b'\n999\n', 1)
        for payload, expected in ((invalid, 'rejected'), (valid, 'moved')):
            ack.write_bytes(b'')
            request.write_bytes(payload)
            os.write(self.master, CLICK_KEY)
            deadline = time.monotonic() + 2
            while not ack.read_text() and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertEqual(ack.read_text(), expected)
        self.assertTrue(posix_readline_idle(self.pid, self.master))
        os.write(self.master, b'X\r')
        self.wait_for('日本語ÄXBC\r\n'.encode('utf-8'))

    def test_mixed_rtl_readline_exact_ltr_target(self):
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        from shelldeck_bash_click import visible_bash_click
        from test_shelldeck_bash_click_21626 import Model
        line = "printf '%s\\n' 'سلام دنیا ABCDEF'"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        target = line.index('D')
        model = Model(line, cols=80)
        self.assertIsNone(visible_bash_click(model, 0, 10 + line.index('س')))
        candidate = visible_bash_click(model, 0, 10 + target)
        self.assertEqual(candidate, (line, len(line), target))
        self.verify_readline_point(line + 'stale', len(line), target, expected='rejected')
        self.verify_readline_point(*candidate)
        os.write(self.master, b'X')
        edited = line[:target] + 'X' + line[target:]
        self.verify_readline_point(edited, target + 1, target + 1)
        os.write(self.master, b'\r')
        self.wait_for('سلام دنیا ABCXDEF\r\n'.encode('utf-8'))

    def test_internal_rtl_readline_exact_target(self):
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        from shelldeck_bash_click import visible_bash_click
        from shelldeck_unicode_cells import paint_spans
        from test_shelldeck_bash_click_21626 import Model
        line = "printf '%s\\n' 'بتثن'"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        start = 10 + line.index('ب')
        model = Model(line, cols=80)
        span = paint_spans(model.row_cells(0))[start]
        target = line.index('ب') + 2
        candidate = visible_bash_click(model, 0, start, rtl_target=(span, 2))
        self.assertEqual(candidate, (line, len(line), target))
        self.verify_readline_point(line, len(line)-1, target, expected='rejected')
        self.verify_readline_point(*candidate)
        os.write(self.master, 'ب'.encode('utf-8'))
        edited = line[:target] + 'ب' + line[target:]
        self.verify_readline_point(edited, target+1, target+1)
        os.write(self.master, b'\r')
        self.wait_for('بتبثن\r\n'.encode('utf-8'))

    def test_internal_rtl_phrase_readline_exact_target(self):
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        from shelldeck_bash_click import visible_bash_click
        from shelldeck_unicode_cells import paint_spans
        from test_shelldeck_bash_click_21626 import Model
        line = "printf '%s\\n' 'بتثن بتثن'"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        start = 10 + line.index('ب')
        model = Model(line, cols=80)
        span = paint_spans(model.row_cells(0))[start]
        target = line.index('ب') + 7
        candidate = visible_bash_click(model, 0, start, rtl_target=(span, 7))
        self.assertEqual(candidate, (line, len(line), target))
        self.verify_readline_point(line, len(line)-1, target, expected='rejected')
        self.verify_readline_point(*candidate)
        os.write(self.master, 'ب'.encode('utf-8'))
        edited = line[:target] + 'ب' + line[target:]
        self.verify_readline_point(edited, target+1, target+1)
        os.write(self.master, b'\r')
        self.wait_for('بتثن بتبثن\r\n'.encode('utf-8'))

    def _check_rtl_space_readline_target(self, index, expected_output):
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        from shelldeck_bash_click import visible_bash_click
        from shelldeck_unicode_cells import paint_spans
        from test_shelldeck_bash_click_21626 import Model
        line = "printf '%s\\n' 'بتثن بتثن'"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        start = 10 + line.index('ب')
        model = Model(line, cols=80)
        span = paint_spans(model.row_cells(0))[start]
        target = line.index('ب') + index
        candidate = visible_bash_click(model, 0, start+4, rtl_target=(span, index))
        self.assertEqual(candidate, (line, len(line), target))
        self.verify_readline_point(line, len(line)-1, target, expected='rejected')
        self.verify_readline_point(*candidate)
        os.write(self.master, b'X')
        edited = line[:target] + 'X' + line[target:]
        self.verify_readline_point(edited, target, target, expected='rejected')
        self.verify_readline_point(edited, target+1, target+1)
        os.write(self.master, b'\r')
        self.wait_for((expected_output+'\r\n').encode('utf-8'))

    def test_rtl_space_before_readline_target(self):
        self._check_rtl_space_readline_target(4, 'بتثنX بتثن')

    def test_rtl_space_after_readline_target(self):
        self._check_rtl_space_readline_target(5, 'بتثن Xبتثن')

    def _check_rtl_keyboard_spaces(self, count):
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        phrase = 'بتثن' + ' '*count + 'بتثن'
        line = "printf '%s\\n' '" + phrase + "'"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        before = line.index(phrase) + 4
        after = before + count
        self.verify_readline_point(line, len(line), after)
        # Bash moves through the actual characters, including each blank.
        for point in range(after-1, before-1, -1):
            os.write(self.master, b'\x1b[D')
            self.verify_readline_point(line, point, point)
        for point in range(before+1, after+1):
            os.write(self.master, b'\x1b[C')
            self.verify_readline_point(line, point, point)
        os.write(self.master, b'\x1b[D')
        target = after-1
        self.verify_readline_point(line, target, target)
        os.write(self.master, b'X')
        edited = line[:target] + 'X' + line[target:]
        self.verify_readline_point(edited, target+1, target+1)
        os.write(self.master, b'\r')
        expected = phrase[:4+count-1] + 'X' + phrase[4+count-1:]
        self.wait_for((expected+'\r\n').encode('utf-8'))

    def test_arrow_keys_single_rtl_space(self):
        self._check_rtl_keyboard_spaces(1)

    def test_arrow_keys_two_rtl_spaces(self):
        self._check_rtl_keyboard_spaces(2)

    def _check_complex_rtl_target(self, index, inserted):
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        from shelldeck_bash_click import visible_bash_click
        from shelldeck_unicode_cells import paint_spans
        from test_shelldeck_bash_click_21626 import Model
        phrase = 'بتثن ۱۲۳ بتثن'
        line = "printf '%s\\n' '" + phrase + "'"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        start = 10 + line.index(phrase)
        model = Model(line, cols=80)
        span = paint_spans(model.row_cells(0))[start]
        target = line.index(phrase) + index
        candidate = visible_bash_click(model, 0, start, rtl_target=(span, index))
        self.assertEqual(candidate, (line, len(line), target))
        self.assertIsNone(visible_bash_click(model, 0, start, rtl_target=(span, 0)))
        self.assertIsNone(visible_bash_click(model, 0, start, rtl_target=(span, len(phrase))))
        self.verify_readline_point(line, len(line)-1, target, expected='rejected')
        self.verify_readline_point(*candidate)
        os.write(self.master, inserted.encode('utf-8'))
        edited = line[:target] + inserted + line[target:]
        self.verify_readline_point(edited, target, target, expected='rejected')
        self.verify_readline_point(edited, target+1, target+1)
        os.write(self.master, b'\r')
        self.wait_for((phrase[:index] + inserted + phrase[index:] + '\r\n').encode('utf-8'))

    def test_complex_rtl_number_readline_target(self):
        self._check_complex_rtl_target(6, '۴')

    def test_complex_rtl_word_readline_target(self):
        self._check_complex_rtl_target(11, 'ب')

    def test_complex_rtl_first_space_before(self):
        self._check_complex_rtl_target(4, 'ب')

    def test_complex_rtl_first_space_after(self):
        self._check_complex_rtl_target(5, '۴')

    def test_complex_rtl_second_space_before(self):
        self._check_complex_rtl_target(8, '۴')

    def test_complex_rtl_second_space_after(self):
        self._check_complex_rtl_target(9, 'ب')

    def test_numeric_rtl_readline_exact_ltr_target(self):
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        from shelldeck_bash_click import visible_bash_click
        from test_shelldeck_bash_click_21626 import Model
        line = "printf '%s\\n' 'قیمت ۱۲٫۵ تومان ABCDEF'"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        target = line.index('D')
        model = Model(line, cols=80)
        self.assertIsNone(visible_bash_click(model, 0, 10 + line.index('۲')))
        candidate = visible_bash_click(model, 0, 10 + target)
        self.assertEqual(candidate, (line, len(line), target))
        self.verify_readline_point(line, len(line)-1, target, expected='rejected')
        self.verify_readline_point(*candidate)
        os.write(self.master, b'X')
        edited = line[:target] + 'X' + line[target:]
        self.verify_readline_point(edited, target + 1, target + 1)
        os.write(self.master, b'\r')
        self.wait_for('قیمت ۱۲٫۵ تومان ABCXDEF\r\n'.encode('utf-8'))

    def test_click_rejects_stale_line_and_point(self):
        from shelldeck_bash_click import CLICK_KEY, encode_click_request
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        line = "printf '%s\\n' ABCDEF"
        os.write(self.master, line.encode())
        self.wait_for(line.encode())
        request = self.prefix.with_name('grid_bash_click')
        for origin, expected in ((len(line), line + 'stale'), (len(line)-1, line)):
            request.write_bytes(encode_click_request(expected, origin, 0))
            os.write(self.master, CLICK_KEY)
            deadline = time.monotonic() + 2
            while request.stat().st_size and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertEqual(request.stat().st_size, 0)
        os.write(self.master, b'X\r')
        self.wait_for(b'ABCDEFX\r\n')

    def test_unicode_click_then_ctrl_c_discards_unsubmitted_assignment(self):
        from shelldeck_key_encoding import encode_key
        from shelldeck_bash_click import posix_readline_idle
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        # No side effects outside this isolated shell, even if the test fails.
        line = "__sd_abort_probe=日本語ÄBC"
        os.write(self.master, line.encode('utf-8'))
        self.wait_for(line.encode('utf-8'))
        target = line.index('B')
        self.verify_readline_point(line, len(line), len(line))
        self.verify_readline_point(line, len(line), target)
        os.write(self.master, b'X')
        edited = line[:target] + 'X' + line[target:]
        # Check the precise edited buffer before interrupting. Do not rely on
        # the terminal sending X followed by the unchanged suffix.
        self.verify_readline_point(edited, target + 1, target + 1)
        self.assertTrue(posix_readline_idle(self.pid, self.master))
        os.write(self.master, encode_key('', 'C', ctrl=True))
        self.wait_for(b'^C')
        self.wait_for_prompt()
        # A new empty Readline buffer is stronger evidence than a new prompt.
        self.verify_readline_point('', 0, 0)
        self.send("printf 'ABORT_STATE:%s\\n' \"${__sd_abort_probe-unset}\"", output=b'ABORT_STATE:unset\r\n')

    def test_click_pasted_multiline_moves_actual_point_without_accept(self):
        import shlex
        from shelldeck_bash_click import posix_readline_idle
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        # The precommand marker must not be created by paste, cursor movement
        # or insertion. Only explicitly pressing Enter may execute the command.
        marker = self.prefix.with_name('multiline_enter_marker')
        self.prefix.write_text(': > ' + shlex.quote(str(marker)), encoding='utf-8')
        line = "(\n    printf 'RESULT:%s\\n' ABCDEF\n\n)"
        os.write(self.master, b"\x1b[200~" + line.encode() + b"\x1b[201~")
        self.wait_for(b"ABCDEF")
        self.wait_for(b")")
        target = line.index("D")
        self.verify_readline_point(line, len(line), target)
        os.write(self.master, b'X')
        edited = line[:target] + 'X' + line[target:]
        # A stale buffer and an incorrect point must both be rejected; then
        # the exact edited buffer must be accepted without executing it.
        self.verify_readline_point(line, target + 1, target + 1, expected='rejected')
        self.verify_readline_point(edited, target, target, expected='rejected')
        self.verify_readline_point(edited, target + 1, len(edited))
        self.assertTrue(posix_readline_idle(self.pid, self.master))
        self.assertFalse(marker.exists(), 'command accepted before explicit Enter')
        os.write(self.master, b'\r')
        # This literal cannot be part of the echoed command itself.
        self.wait_for(b'RESULT:ABCXDEF\r\n')
        self.wait_for_prompt()
        self.assertTrue(marker.is_file())

    def test_real_vt_grid_pasted_multiline_click(self):
        """Full PTY output -> pyte grid -> candidate -> actual Readline edit."""
        import fcntl
        import struct
        import termios
        from shelldeck_bash_click import CLICK_KEY, encode_click_request, visible_bash_click
        import shelldeck_vt_screen as vt
        if not vt.is_available():
            self.skipTest("pyte not installed")
        if self.prefix.with_name('grid_bash_click_ready').read_text() != "ready":
            self.skipTest("Bash 4.4 or later required")
        fcntl.ioctl(self.master, termios.TIOCSWINSZ, struct.pack('HHHH', 24, 80, 0, 0))
        # Redraw the actual prompt after applying explicit terminal geometry.
        os.write(self.master, b'\x0c')
        model = vt.VtScreen(rows=24, cols=80)
        model.feed(b'\x1b[?2004h' + self.wait_for_prompt())
        command = "(\n    printf '%s\\n' ABCDEF\n\n)"
        os.write(self.master, b'\x1b[200~' + command.encode() + b'\x1b[201~')
        # Read through the last pasted line. SGR highlighting differs by
        # Readline version, so do not depend on a particular reset escape.
        model.feed(self.wait_for(b'ABCDEF') + self.wait_for(b')'))
        row = next(i for i, text in enumerate(model.display()) if 'ABCDEF' in text)
        col = model.display()[row].index('ABCDEF') + 3
        candidate = visible_bash_click(model, row, col)
        self.assertEqual(candidate, (command, len(command), command.index('D')))
        request = self.prefix.with_name('grid_bash_click')
        ack = request.with_name(request.name + '_ack')
        request.write_bytes(encode_click_request(*candidate))
        os.write(self.master, CLICK_KEY)
        deadline = time.monotonic() + 2
        while not ack.read_text() and time.monotonic() < deadline:
            time.sleep(.01)
        self.assertEqual(ack.read_text(), 'moved')
        os.write(self.master, b'X\r')
        self.wait_for(b'ABCXDEF\r\n')

    def test_prefix_on_each_enter_change_disable_and_bash_cls(self):
        self.prefix.write_text("printf '__BEFORE__\\n'", encoding="utf-8")
        one = self.send("printf '__ONE__\\n'", output=b"__ONE__\r\n")
        two = self.send("printf '__TWO__\\n'", output=b"__TWO__\r\n")
        self.assertLess(one.index(b"__BEFORE__\r\n"), one.index(b"__ONE__\r\n"))
        self.assertLess(two.index(b"__BEFORE__\r\n"), two.index(b"__TWO__\r\n"))
        self.prefix.write_text("", encoding="utf-8")
        three = self.send("printf '__THREE__\\n'", output=b"__THREE__\r\n")
        self.assertIn(b"__THREE__", three)
        self.assertNotIn(b"__BEFORE__\r\n", three)
        aliased = self.send("declare -F cls", output=b"cls\r\n")
        self.assertIn(b"cls\r\n", aliased)
        self.prefix.write_text("clear", encoding="utf-8")
        cleared = self.send("printf '__CLEARED__\\n'", output=b"__CLEARED__\r\n")
        self.assertTrue(b"\x1b[H" in cleared or b"\x1b[2J" in cleared, cleared)

    def test_stateful_prefix_and_no_prefix_for_program_stdin(self):
        self.prefix.write_text("cd /tmp; export SHELLDECK_PRECHECK=worked", encoding="utf-8")
        result = self.send('printf "__STATE__:%s:%s\\n" "$PWD" "$SHELLDECK_PRECHECK"', output=b"__STATE__:/tmp:worked\r\n")
        self.assertIn(b"__STATE__:/tmp:worked", result)
        self.prefix.write_text("printf '__RUN__\\n'", encoding="utf-8")
        os.write(self.master, b"read -p 'ANSWER> ' answer; printf '__VALUE__:%s\\n' \"$answer\"\r")
        # Die Antwort kommt zum Shell-Builtin read, das NICHT den Bash-Readline-
        # Accept-Line-Hook ausloest. Verlaesslich pruefen wir den Gesamtauszug.
        self.wait_for(b"\rANSWER> ")
        os.write(self.master, b"secret-answer\r")
        complete = self.wait_for(b"__VALUE__:secret-answer\r\n") + self.wait_for_prompt()
        self.assertIn(b"__VALUE__:secret-answer", complete)
        self.assertNotIn(b"__RUN__\r\n__RUN__", complete)

    def test_empty_enter_does_not_run_prefix(self):
        self.prefix.write_text("printf '__EMPTY_BAD__\\n'", encoding="utf-8")
        os.write(self.master, b"\r")
        result = self.wait_for_prompt()
        self.assertNotIn(b"__EMPTY_BAD__", result)


class PromptOnlyConfigurationTests(unittest.TestCase):
    def test_no_custom_prompt_keeps_readline_hook(self):
        import subprocess
        directory, path = create_bash_prompt_rc(
            {"prompt": "#86EFAC", "environment": "#67E8F9"}, include_prompt=False)
        try:
            content = Path(path).read_text(encoding="utf-8")
            self.assertNotIn("PROMPT_COMMAND=__shelldeck_update_prompt", content)
            self.assertIn("__shelldeck_grid_before_enter", content)
            self.assertIn('cls() { command clear "$@"; }', content)
            checked = subprocess.run(["bash", "-n", path], capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stderr)
        finally:
            directory.cleanup()


class WidgetInputBridgeTests(unittest.TestCase):
    """Der echte Qt-Gitterpfad muss vor dem PTY-Write synchronisieren."""

    @staticmethod
    def widget_method(name):
        source = Path(__file__).with_name("shelldeck_terminal_widget.py")
        tree = ast.parse(source.read_text(encoding="utf-8"))
        widget = next(x for x in tree.body
                      if isinstance(x, ast.ClassDef) and x.name == "ShellDeckTerminalWidget")
        method = next(x for x in widget.body
                      if isinstance(x, ast.FunctionDef) and x.name == name)
        ns = {"Path": Path}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[method], type_ignores=[])),
                     str(source), "exec"), ns)
        return ns[name]

    def test_grid_write_syncs_current_prefix_before_raw_pty_input(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "grid_precommand"
            path.write_text("")
            calls = []
            window = SimpleNamespace(active_pre_command_text=lambda: "echo PREFIX")
            class Process:
                def write(self, data):
                    calls.append((bytes(data), path.read_text()))
                    return len(data)
            tab = SimpleNamespace(
                window=window, process=Process(), shell_type="bash",
                real_terminal_active=True, _shelldeck_grid_precommand_file=str(path),
                _shelldeck_grid_precommand_last=None,
                process_uses_pty_engine=lambda: True,
            )
            tab.sync_grid_precommand_file = MethodType(self.widget_method("sync_grid_precommand_file"), tab)
            tab._write_terminal_grid_input = MethodType(self.widget_method("_write_terminal_grid_input"), tab)
            tab._write_terminal_grid_input(b"pwd\r")
            self.assertEqual(calls, [(b"pwd\r", "echo PREFIX")])
            self.assertEqual(path.read_text(), "echo PREFIX")
            tab.real_terminal_active = False
            tab._write_terminal_grid_input(b"x")
            self.assertEqual(calls[-1], (b"x", ""))
            self.assertEqual(path.read_text(), "")

    def test_no_hook_for_non_bash_or_qprocess(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "grid_precommand"
            path.write_text("old")
            tab = SimpleNamespace(
                window=SimpleNamespace(active_pre_command_text=lambda: "echo PREFIX"),
                shell_type="powershell", real_terminal_active=True,
                _shelldeck_grid_precommand_file=str(path),
                _shelldeck_grid_precommand_last=None,
                process_uses_pty_engine=lambda: True,
            )
            handler = self.widget_method("sync_grid_precommand_file")
            self.assertFalse(handler(tab))
            self.assertEqual(path.read_text(), "")
            tab.shell_type = "bash"
            tab.process_uses_pty_engine = lambda: False
            self.assertFalse(handler(tab))
            self.assertEqual(path.read_text(), "")


if __name__ == "__main__":
    unittest.main()
