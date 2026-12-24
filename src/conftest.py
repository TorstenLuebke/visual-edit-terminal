"""Test-only Qt finalizers; no change to application startup or shutdown."""
import pytest
from shelldeck_test_qt import finalize_test_objects, qt_test_activity


@pytest.fixture(scope='session', autouse=True)
def shelldeck_qt_session_cleanup():
    # Function/module fixtures have finished by the time this is finalized.
    yield
    finalize_test_objects()


@pytest.fixture(autouse=True)
def shelldeck_qt_case_cleanup():
    # The test frame has returned and ordinary function fixtures (including
    # monkeypatch) have been finalized before this autouse fixture is torn down.
    # Skip pure Python tests that did not touch the shared Qt test application.
    before = qt_test_activity()
    yield
    finalize_test_objects(since=before)
