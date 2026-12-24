"""Theme localization: catalog integrity, stable scheme IDs, preview and rollback."""
from copy import deepcopy
from types import SimpleNamespace, MethodType
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_theme import THEME_KEYS, THEME_ROWS
from test_shelldeck_i18n_21628 import _method


SCHEMES = (('System', 'theme.system', 'system'), ('Dunkel', 'theme.dark', 'dark'),
           ('Hell', 'theme.light', 'light'), ('Hoher Kontrast', 'theme.high_contrast', 'dark'))


@pytest.mark.parametrize('code', LANGUAGES)
def test_theme_catalog_and_stable_scheme_selection(code):
    assert set(THEME_ROWS) == set(LANGUAGES)
    assert len(THEME_KEYS) == len(set(THEME_KEYS)) == 32
    for key, text in zip(THEME_KEYS, THEME_ROWS[code]):
        assert text.strip()
        if key == 'help.theme_update':
            assert text in CATALOGS[code]['help.language_body']
        else:
            assert translate(key, code) == text
    assert len({translate(key, code) for _, key, _ in SCHEMES}) == 4
    defaults = _method('default_theme_config', {})(None)
    normalize = _method('normalize_color_scheme_name', {})
    choose = Mock()
    host = SimpleNamespace(ui_language=code, color_scheme_name='Hell', theme_mode='light',
                           theme_config=deepcopy(defaults), save_settings=Mock(), apply_color_scheme=Mock())
    host.normalize_color_scheme_name = lambda value: normalize(host, value)
    method = _method('show_color_dialog', dict(translate=translate, localized_choice_input=choose))
    choose.return_value = ('Dunkel', False)
    method(host)
    choose.assert_called_once_with(host, translate('settings.colors', code),
                                   translate('theme.choose_scheme', code),
                                   tuple((identifier, translate(key, code)) for identifier, key, _ in SCHEMES),
                                   'Hell', code)
    assert host.color_scheme_name == 'Hell' and host.theme_mode == 'light'
    assert host.theme_config == defaults
    host.save_settings.assert_not_called()
    host.apply_color_scheme.assert_not_called()
    for identifier, _, mode in SCHEMES:
        choose.return_value = (identifier, True)
        method(host)
        assert host.color_scheme_name == identifier and host.theme_mode == mode
        if identifier != 'Hoher Kontrast':
            assert host.theme_config == defaults
        else:
            expected = deepcopy(defaults)
            expected['dark'].update(background='#101010', foreground='#FFFFFF',
                                    input_background='#181818', accent='#339CFF', contrast=85)
            assert host.theme_config == expected
    assert host.save_settings.call_count == host.apply_color_scheme.call_count == 4


def test_real_qt_choice_keeps_data_even_with_identical_labels():
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMainWindow, QComboBox, QDialogButtonBox
    from shelldeck_i18n_dialogs import localized_choice_input
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    app = get_test_application()
    host = QMainWindow()
    errors = []
    def run(accepted):
        def inspect():
            dialog = app.activeModalWidget()
            try:
                assert dialog is not None
                combo = dialog.findChild(QComboBox)
                assert combo.currentData() == 'second'
                assert combo.itemText(0) == combo.itemText(1) == '同じ'
                box = dialog.findChild(QDialogButtonBox)
                assert box.button(QDialogButtonBox.StandardButton.Ok).text() == translate('dialog.ok', 'ja')
                assert box.button(QDialogButtonBox.StandardButton.Cancel).text() == translate('qc.cancel', 'ja')
                combo.setCurrentIndex(0)
                (dialog.accept if accepted else dialog.reject)()
            except BaseException as exc:
                errors.append(exc)
                if dialog is not None:
                    dialog.reject()
        QTimer.singleShot(0, inspect)
        result = localized_choice_input(host, 'test', 'test', (('first', '同じ'), ('second', '同じ')), 'second', 'ja')
        if errors:
            raise errors.pop(0)
        assert result == ('first', accepted)
    try:
        run(False)
        run(True)
    finally:
        dispose_widget(host)
        collect_test_objects()


def test_real_qt_design_preview_cancel_and_accept():
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtGui import QColor
    from PySide6.QtWidgets import QMainWindow, QComboBox, QDialogButtonBox, QFormLayout, QSlider, QLabel, QColorDialog
    from main import TerminalWindow
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    app = get_test_application()
    host = QMainWindow()
    host.ui_language = 'es'
    host.color_scheme_name = 'Dunkel'
    host.theme_mode = 'dark'
    host.window_opacity = 95
    for name in ('default_theme_config', 'normalize_hex_color', 'merge_terminal_colors', 'rgba_color', 'current_theme_key'):
        setattr(host, name, MethodType(getattr(TerminalWindow, name), host))
    host.system_theme_key = lambda: 'dark'
    host.theme_config = host.default_theme_config()
    host.save_settings = Mock()
    host.apply_color_scheme = Mock()
    before = deepcopy(host.theme_config)
    errors = []
    def run(accept):
        def inspect():
            dialog = app.activeModalWidget()
            try:
                assert dialog is not None
                assert dialog.windowTitle() == translate('settings.theme', 'es')
                combo = dialog.findChild(QComboBox)
                assert combo.currentData() == 'dark'
                assert combo.itemText(combo.findData('light')) == translate('theme.light', 'es')
                combo.setCurrentIndex(combo.findData('light'))
                assert host.theme_mode == 'light'
                form = dialog.findChild(QFormLayout)
                fields = {form.itemAt(i, QFormLayout.ItemRole.LabelRole).widget().text():
                          form.itemAt(i, QFormLayout.ItemRole.FieldRole).widget()
                          for i in range(form.rowCount())
                          if form.itemAt(i, QFormLayout.ItemRole.LabelRole) is not None
                          and isinstance(form.itemAt(i, QFormLayout.ItemRole.LabelRole).widget(), QLabel)
                          and form.itemAt(i, QFormLayout.ItemRole.FieldRole) is not None}
                button = fields[translate('theme.accent', 'es') + ':']
                def inspect_picker():
                    picker = app.activeModalWidget()
                    try:
                        assert isinstance(picker, QColorDialog)
                        assert picker.windowTitle() == translate('theme.accent', 'es')
                        buttons = picker.findChild(QDialogButtonBox)
                        assert buttons.button(QDialogButtonBox.StandardButton.Cancel).text() == translate('qc.cancel', 'es')
                        picker.setCurrentColor(QColor('#123456'))
                        assert host.theme_config['light']['accent'] == '#123456'
                        picker.reject()
                    except BaseException as exc:
                        errors.append(exc)
                        if picker is not None:
                            picker.reject()
                QTimer.singleShot(0, inspect_picker)
                button.click()
                if errors:
                    raise errors.pop(0)
                assert host.theme_config['light']['accent'] == before['light']['accent']
                fields[translate('theme.contrast', 'es')].findChild(QSlider).setValue(80)
                fields[translate('theme.background_opacity', 'es')].findChild(QSlider).setValue(70)
                fields[translate('theme.window_transparency', 'es')].findChild(QSlider).setValue(85)
                assert host.theme_config['light']['contrast'] == 80
                assert host.theme_config['light']['background_opacity'] == 70
                assert host.window_opacity == 85
                box = dialog.findChild(QDialogButtonBox)
                assert box.button(QDialogButtonBox.StandardButton.Ok).text() == translate('dialog.ok', 'es')
                (dialog.accept if accept else dialog.reject)()
            except BaseException as exc:
                errors.append(exc)
                if dialog is not None:
                    dialog.reject()
        QTimer.singleShot(0, inspect)
        TerminalWindow.show_theme_dialog(host)
        if errors:
            raise errors.pop(0)
        # Test-owned dialog is destroyed between runs to avoid stale Qt children.
        from PySide6.QtWidgets import QDialog
        for dialog in host.findChildren(QDialog, options=Qt.FindChildOption.FindDirectChildrenOnly):
            dispose_widget(dialog)
    try:
        run(False)
        assert host.theme_config == before and host.theme_mode == 'dark'
        assert host.window_opacity == 95 and host.color_scheme_name == 'Dunkel'
        host.save_settings.assert_not_called()
        run(True)
        assert host.theme_mode == 'light' and host.color_scheme_name == 'Hell'
        assert host.theme_config['dark'] == before['dark']
        assert host.theme_config['light']['contrast'] == 80
        assert host.theme_config['light']['background_opacity'] == 70
        assert host.window_opacity == 85
        host.save_settings.assert_called_once_with()
    finally:
        dispose_widget(host)
        collect_test_objects()
