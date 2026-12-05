"""Real ShellDeck binary tests; build Rust release before running."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
BINARY = Path(os.environ.get('SHELLDECK_TEST_BINARY', str(ROOT / 'rust' / 'shelldeck-shell' / 'target' / 'release' / ('shelldeck-shell.exe' if os.name == 'nt' else 'shelldeck-shell'))))
PYTHON = '"' + Path(sys.executable).as_posix() + '"'


@unittest.skipUnless(BINARY.is_file(), 'Rust shell binary not built')
class NativeAssignments(unittest.TestCase):
    def run_shell(self, lines, cwd=None):
        env = dict(os.environ, SD_SCOPE='original')
        env.pop('SD_SECOND', None)
        return subprocess.run([str(BINARY.resolve())], input='\n'.join(lines) + '\n',
                              text=True, encoding='utf-8', errors='replace',
                              capture_output=True, timeout=20, cwd=cwd, env=env)

    def test_multiple_and_quoted_assignments_are_temporary(self):
        command = PYTHON + ''' -c 'import os; print("RESULT="+os.getenv("SD_SCOPE", "")+"|"+os.getenv("SD_SECOND", "missing"))' '''
        result = self.run_shell(['SD_SCOPE="hello world" SD_SECOND=\'a&b=c\' ' + command,
                                 command, 'exit 0'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('RESULT=hello world|a&b=c', result.stdout)
        self.assertIn('RESULT=original|missing', result.stdout)
        self.assertNotIn('shell host error', result.stderr)

    def test_per_pipeline_stage_and_redirection(self):
        producer = PYTHON + ''' -c 'import os; print(os.environ["SD_SCOPE"])' '''
        consumer = PYTHON + ''' -c 'import os,sys; print(sys.stdin.read().strip()+"/"+os.environ["SD_SCOPE"])' '''
        with tempfile.TemporaryDirectory() as folder:
            result = self.run_shell(['SD_SCOPE=left ' + producer + ' | SD_SCOPE=right ' + consumer + ' > result.txt', 'exit'], cwd=folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((Path(folder) / 'result.txt').read_text().strip(), 'left/right')

    def test_assignment_like_argument_not_consumed(self):
        result = self.run_shell([PYTHON + ''' -c 'import sys; print("ARG="+sys.argv[1])' SD_SCOPE=value''', 'exit'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('ARG=SD_SCOPE=value', result.stdout)

    def test_nonzero_and_spawn_error_cannot_report_success_on_eof(self):
        result = self.run_shell([PYTHON + " -c 'import sys; sys.exit(17)'"])
        self.assertEqual(result.returncode, 17, result.stderr)
        result = self.run_shell(['SD_SCOPE=test __shelldeck_nonexistent_command_297__'])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('shell host error', result.stderr)

    def test_chain_preserves_normal_status(self):
        result = self.run_shell(['SD_SCOPE=temporary ' + PYTHON + " -c 'import sys; sys.exit(7)' || echo RECOVERED", 'exit'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('RECOVERED', result.stdout)

    def test_activated_venv(self):
        import venv
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / '.venv'
            venv.EnvBuilder(with_pip=False).create(target)
            activate = '.venv/Scripts/activate' if os.name == 'nt' else '.venv/bin/activate'
            result = self.run_shell(['source ' + activate, 'SD_SCOPE=temporary python -c \'import os,sys; print("VENV="+sys.prefix); print("SCOPE="+os.environ["SD_SCOPE"])\'', 'exit'], cwd=folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('SCOPE=temporary', result.stdout)
            self.assertIn('VENV='+str(target), result.stdout)


if __name__ == '__main__':
    unittest.main()
