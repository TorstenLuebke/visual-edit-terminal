"""Read the actual shell cwd without sending input to it."""
import ast
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

# Execute the exact production methods without requiring a Qt installation.
source = Path(__file__).with_name('shelldeck_terminal_widget.py')
tree = ast.parse(source.read_text(encoding='utf-8'))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef)
           and n.name == 'ShellDeckTerminalWidget')

class PosixPtyChild:
    def __init__(self, pid):
        self.pid = pid

class PtyTerminalProcess:
    def __init__(self, pid):
        self._pty = PosixPtyChild(pid)

namespace = dict(os=os, sys=sys, Path=Path, PtyTerminalProcess=PtyTerminalProcess,
                 PosixPtyChild=PosixPtyChild, re=__import__('re'))
methods = [n for n in cls.body if isinstance(n, ast.FunctionDef)
           and n.name in {'live_shell_working_directory', 'guess_current_directory'}]
exec(compile(ast.Module(body=methods, type_ignores=[]), str(source), 'exec'), namespace)

class Tab:
    live_shell_working_directory = namespace['live_shell_working_directory']
    guess_current_directory = namespace['guess_current_directory']
    def __init__(self, process, stale):
        self.process = process
        self.current_working_directory = stale
        self.output_area = SimpleNamespace(toPlainText=lambda: f'user@host:{stale}$\nbash-5.3$')
    def process_is_running(self, process):
        return process is not None

@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux /proc required')
class LiveDirectoryTests(unittest.TestCase):
    def test_bash_cd_overrides_old_prompt_and_cached_path(self):
        with tempfile.TemporaryDirectory() as old, tempfile.TemporaryDirectory(prefix='Git Desk ') as new:
            with subprocess.Popen(['bash', '--noprofile', '--norc'], cwd=old,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True) as shell:
                try:
                    import shlex
                    shell.stdin.write(f'cd -- {shlex.quote(new)}\nprintf "ready\\n"\n')
                    shell.stdin.flush()
                    self.assertEqual(shell.stdout.readline().strip(), 'ready')
                    for process in (PtyTerminalProcess(shell.pid),
                                    SimpleNamespace(processId=lambda: shell.pid)):
                        with self.subTest(process=type(process).__name__):
                            self.assertEqual(Tab(process, old).guess_current_directory(), new)
                finally:
                    shell.stdin.close()
                    shell.wait(timeout=5)

    def test_gui_pid_is_never_used(self):
        tab = Tab(SimpleNamespace(processId=os.getpid), '/tmp')
        self.assertEqual(tab.live_shell_working_directory(), '')
        self.assertEqual(tab.guess_current_directory(), '/tmp')

    def test_no_running_shell_uses_existing_fallback(self):
        tab = Tab(None, '/tmp')
        self.assertEqual(tab.live_shell_working_directory(), '')
        self.assertEqual(tab.guess_current_directory(), '/tmp')

if __name__ == '__main__':
    unittest.main()
