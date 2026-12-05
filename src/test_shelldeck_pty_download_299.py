"""Real Linux PTY transport tests, without network, Rust or Qt."""
import os
import random
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from test_shelldeck_pty_lifecycle import extract_class, extract_method, RecordingSignal


@unittest.skipUnless(sys.platform.startswith('linux'), 'Linux PTY required')
class PtyDownloadTests(unittest.TestCase):
    def child_class(self):
        return extract_class('PosixPtyChild', {'os': os, 'shlex': shlex})

    def run_pty(self, args, cwd=None, timeout=20):
        child = self.child_class().spawn(shlex.join(args), cwd=cwd)
        try:
            output = bytearray()
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                try:
                    output.extend(child.read(4096))
                except EOFError:
                    break
            else:
                self.fail('PTY output did not reach EOF')
            self.assertTrue(child.wait_for_exit(2))
            return child.exitstatus, bytes(output)
        finally:
            if child.isalive():
                child.kill()
                child.wait_for_exit(1)
            child.close()

    def test_large_stdout_stderr_are_not_lost(self):
        code = ('import os; ' '[(os.write(1,b"O"*2048),os.write(2,b"E"*2048)) for _ in range(512)]')
        status, output = self.run_pty([sys.executable, '-c', code])
        self.assertEqual(status, 0)
        self.assertEqual(output.count(b'O'), 2048*512)
        self.assertEqual(output.count(b'E'), 2048*512)

    @unittest.skipUnless(shutil.which('git'), 'Git not installed')
    def test_local_git_clone_progress_and_integrity(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'source'
            source.mkdir()
            def git(*args):
                return subprocess.run(['git', '-C', str(source), *args], check=True, capture_output=True)
            git('init', '-q')
            rng = random.Random(299)
            for index in range(180):
                (source / f'blob{index:03d}').write_bytes(rng.randbytes(32768))
            git('add', '.')
            git('-c', 'user.name=ShellDeck Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'fixture')
            target = Path(folder) / 'clone'
            status, output = self.run_pty(['git', 'clone', '--progress', source.as_uri(), str(target)])
            self.assertEqual(status, 0, output[-1000:])
            self.assertIn(b'Receiving objects:', output)
            self.assertIn(b'100%', output)
            subprocess.run(['git', '-C', str(target), 'fsck', '--full'], check=True, capture_output=True)
            self.assertEqual(len(list(target.glob('blob*'))), 180)

    def test_ctrl_c_interrupts_foreground(self):
        child = self.child_class().spawn(shlex.join([sys.executable, '-u', '-c', 'import time; print("READY"); time.sleep(30)']))
        try:
            data = bytearray()
            deadline = time.monotonic()+5
            while b'READY' not in data and time.monotonic() < deadline:
                data.extend(child.read(4096))
            self.assertIn(b'READY', data)
            child.write(b'\x03')
            self.assertTrue(child.wait_for_exit(3))
            self.assertEqual(child.exitstatus, 130)
        finally:
            if child.isalive():
                child.kill()
                child.wait_for_exit(1)
            child.close()

    def test_real_read_error_is_not_eof(self):
        child_type = self.child_class()
        child = object.__new__(child_type)
        child._closed = False
        child.fd = 123
        import errno
        with patch('select.select', return_value=([123], [], [])), patch('os.read', side_effect=OSError(errno.EBADF, 'bad fd')):
            with self.assertRaises(OSError):
                child.read()
        with patch('select.select', return_value=([123], [], [])), patch('os.read', side_effect=OSError(errno.EIO, 'slave closed')):
            with self.assertRaises(EOFError):
                child.read()
        child._closed = True

    def test_transport_error_is_not_masked_by_child_exit_zero(self):
        run = extract_method('PtyReaderThread', 'run', {'QProcess': SimpleNamespace(ExitStatus=SimpleNamespace(NormalExit=0))})
        class Child:
            exitstatus = 0
            def read(self, _size): raise OSError('test transport failure')
            def isalive(self): return False
        reader = SimpleNamespace(pty_process=Child(), output_ready=RecordingSignal(), error_ready=RecordingSignal(), finished_ready=RecordingSignal(), isInterruptionRequested=lambda: False)
        run(reader)
        self.assertEqual(reader.finished_ready.events, [(1, 0)])
        self.assertIn('test transport failure', reader.error_ready.events[0][0])


if __name__ == '__main__':
    unittest.main()
