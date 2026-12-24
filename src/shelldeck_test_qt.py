"""Shared Qt ownership for ShellDeck's offscreen integration tests only.

Keep the application wrapper alive while Python destroys Qt-backed test objects.
Destroy widgets at the end of each test, not during interpreter finalization.
Imports are lazy so the pure Python tests remain usable without Qt.
"""
import gc

_application = None
_activity = 0


def get_test_application():
    from PySide6.QtWidgets import QApplication

    global _application, _activity
    if _application is None:
        _application = QApplication.instance() or QApplication([])
    _activity += 1
    return _application


def qt_test_activity():
    """Generation used by the test finalizers; does not initialize Qt."""
    return _activity


def flush_deferred_deletes():
    from PySide6.QtCore import QCoreApplication, QEvent

    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def dispose_widget(widget):
    """Close and drain a test-owned root, including its QObject children.

    Drain earlier deleteLater requests first. A root or one of its children
    might already be scheduled for deletion by the application code itself.
    Recheck validity before touching the wrapper again.
    """
    from shiboken6 import isValid

    global _activity
    _activity += 1
    flush_deferred_deletes()
    if isValid(widget):
        widget.close()
        flush_deferred_deletes()
        if isValid(widget):
            widget.deleteLater()
            flush_deferred_deletes()
    assert not isValid(widget), 'Qt test widget was not destroyed'


def collect_test_objects():
    """Collect cycles and drain deferred deletions while Qt is still alive.

    Run a second pass for cycles released by the first deletion pass. Do not
    process arbitrary events or start timers/processes during test cleanup.
    """
    flush_deferred_deletes()
    for _ in range(2):
        gc.collect()
        flush_deferred_deletes()


def finalize_test_objects(since=None):
    """Finalizer after test/fixture references are released, or at session end.

    No Qt dependency is loaded for a pure-Python test session. No QApplication
    or foreign widget is forcibly destroyed and native failures remain visible.
    """
    if _application is None or (since is not None and since == _activity):
        return
    collect_test_objects()
