"""Standard dialog localization: labels only, stable IDs and cancellation."""
import ast
import re
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_standard import STANDARD_KEYS, STANDARD_ROWS
from test_shelldeck_i18n_21628 import _method


DIALOGS = Path(__file__).with_name('shelldeck_i18n_dialogs.py')


def _plain_label(text):
    return re.sub(r" \(&[A-Z]\)$", "", text).replace("&", "")


def _helpers(**namespace):
    tree = ast.parse(DIALOGS.read_text(encoding='utf-8'))
    names = {'standard_dialog_labels', '_with_mnemonic', 'localize_standard_dialog'}
    env = dict(translate=translate, **namespace)
    exec(compile(ast.Module(body=[node for node in tree.body
                                if isinstance(node, ast.FunctionDef) and node.name in names],
                            type_ignores=[]), str(DIALOGS), 'exec'), env)
    return env


@pytest.mark.parametrize('code', LANGUAGES)
def test_standard_catalog_and_engine_selection(code):
    assert len(STANDARD_KEYS) == len(set(STANDARD_KEYS)) == 29
    assert set(STANDARD_ROWS) == set(LANGUAGES)
    for key, value in zip(STANDARD_KEYS, STANDARD_ROWS[code], strict=True):
        assert value.strip()
        if key == 'help.standard_update':
            assert value in CATALOGS[code]['help.language_body']
        else:
            assert translate(key, code) == value
    helpers = _helpers()
    for context, count in (('QColorDialog', 12), ('QFontDialog', 8)):
        pairs = helpers['standard_dialog_labels'](context, code)
        assert len(dict(pairs)) == count
        used = set()
        for source, label in pairs:
            decorated = helpers['_with_mnemonic'](source, label, used)
            assert _plain_label(decorated) == label
            if '&' in source:
                assert decorated[decorated.index('&') + 1].casefold() == source[source.index('&') + 1].casefold()
    choose = Mock(return_value=('pty', False))
    host = SimpleNamespace(ui_language=code, terminal_engine='qprocess',
                           current_terminal=lambda: SimpleNamespace(terminal_engine='auto'),
                           normalize_terminal_engine=lambda value: value,
                           set_terminal_engine=Mock())
    select = _method('select_terminal_engine', dict(translate=translate, localized_choice_input=choose))
    select(host)
    choose.assert_called_once_with(host, translate('settings_dialog.engine', code),
                                   translate('standard.engine_prompt', code),
                                   tuple((value, translate('toolbar.engine_'+value, code))
                                         for value in ('auto', 'qprocess', 'pty')), 'auto', code)
    host.set_terminal_engine.assert_not_called()
    for identifier in ('auto', 'qprocess', 'pty'):
        choose.return_value = (identifier, True)
        select(host)
        host.set_terminal_engine.assert_called_with(identifier, show_message=True,
                                                    save=True, user_choice=identifier != 'auto')
    host.set_terminal_engine.reset_mock()
    choose.return_value = ('unknown', True)
    select(host)
    host.set_terminal_engine.assert_not_called()


def test_path_operations_preserve_data_and_cancel(tmp_path):
    class Tab:
        def guess_current_directory(self):
            return str(tmp_path / '日本語 & path')
    tab = Tab()
    path = tab.guess_current_directory()
    host = SimpleNamespace(ui_language='fa', current_terminal=lambda: tab,
                           add_saved_path=Mock(), saved_paths=[{'name': 'same', 'path': '/one'},
                                                              {'name': 'same', 'path': '/two'}],
                           rebuild_saved_paths_menu=Mock(), save_settings=Mock())
    text = Mock(return_value=('Custom & نام', False))
    env = dict(translate=translate, TerminalTab=Tab, Path=Path, localized_text_input=text)
    save = _method('save_current_path', env)
    save(host)
    host.add_saved_path.assert_not_called()
    text.return_value = ('Custom & نام', True)
    save(host)
    host.add_saved_path.assert_called_once_with('Custom & نام', path)
    host.add_saved_path.reset_mock()
    native = Mock(return_value='')
    env['QFileDialog'] = SimpleNamespace(getExistingDirectory=native)
    manual = _method('save_manual_path', env)
    text.return_value = (path, False)
    manual(host)
    host.add_saved_path.assert_not_called()
    text.side_effect = [(path, True), ('手動', True)]
    manual(host)
    host.add_saved_path.assert_called_once_with('手動', path)
    choose = Mock(return_value=(1, False))
    delete = _method('delete_saved_path', dict(translate=translate, localized_choice_input=choose))
    delete(host)
    assert len(host.saved_paths) == 2
    host.save_settings.assert_not_called()
    choose.return_value = (1, True)
    delete(host)
    assert host.saved_paths == [{'name': 'same', 'path': '/one'}]
    host.save_settings.assert_called_once_with()


def test_shell_and_rename_use_ids_and_original_text():
    class Tab:
        shell_type = 'bash'
        custom_title = '手動 & name'
        title = 'original'
        restart_shell = Mock()
    tab = Tab()
    host = SimpleNamespace(ui_language='ja', current_terminal=lambda: tab, shell_type='bash',
                           available_shell_backends=lambda: [{'id':'bash', 'label':'same'},
                                                             {'id':'zsh', 'label':'same'}],
                           normalize_shell_type=lambda s: s, shell_backend_label=lambda s: s,
                           update_tab_title=Mock(), save_settings=Mock())
    choose = Mock(return_value=('zsh', False))
    shell = _method('select_shell', dict(translate=translate, localized_choice_input=choose, TerminalTab=Tab))
    shell(host)
    assert tab.shell_type == 'bash' and tab.custom_title == '手動 & name'
    tab.restart_shell.assert_not_called()
    choose.return_value = ('zsh', True)
    shell(host)
    assert host.shell_type == tab.shell_type == 'zsh'
    tab.restart_shell.assert_called_once_with()
    host.save_settings.assert_called_once_with()
    host.save_settings.reset_mock()
    tab.custom_title = '手動 & name'
    text = Mock(return_value=('changed', False))
    rename = _method('rename_current_tab', dict(translate=translate, localized_text_input=text, TerminalTab=Tab))
    rename(host)
    text.assert_called_once_with(host, translate('file.rename', 'ja'),
                                 translate('standard.tab_name', 'ja'), 'ja', text='手動 & name')
    assert tab.custom_title == '手動 & name'
    host.save_settings.assert_not_called()
    text.return_value = ('新しい & name', True)
    rename(host)
    assert tab.title == tab.custom_title == '新しい & name'
    host.update_tab_title.assert_called_once_with(tab)
    host.save_settings.assert_called_once_with()


def test_local_labels_only_even_with_existing_qt_translation():
    class Label:
        def __init__(self, value): self.value = value
        def text(self): return self.value
        def setText(self, value): self.value = value
    class Button(Label): pass
    class Group:
        def __init__(self, value): self.value = value
        def title(self): return self.value
        def setTitle(self, value): self.value = value
    label = Label('Système existant')
    input_label = Label('user name & path')
    button = Button('&Underline')
    group = Group('Effects')
    children = {Label:[label, input_label], Button:[button], Group:[group]}
    core = SimpleNamespace(translate=lambda ctx, source: 'Système existant' if source == '&Font' else source)
    buttons = Mock()
    helpers = _helpers(QLabel=Label, QAbstractButton=Button, QGroupBox=Group,
                       QCoreApplication=core, localize_dialog_buttons=buttons)
    dialog = SimpleNamespace(findChildren=lambda typ: children[typ])
    helpers['localize_standard_dialog'](dialog, 'QFontDialog', 'es')
    assert _plain_label(label.text()) == translate('standard.font','es')
    assert _plain_label(button.text()) == translate('standard.underline','es')
    assert group.title() == translate('standard.effects','es')
    assert input_label.text() == 'user name & path'
    buttons.assert_called_once_with(dialog, 'es')


def test_real_qt_color_and_font_dialog_labels():
    pytest.importorskip('PySide6')
    from PySide6.QtGui import QColor, QFont
    from PySide6.QtWidgets import (QColorDialog, QFontDialog, QLabel, QAbstractButton,
                                   QGroupBox, QDialogButtonBox)
    from shelldeck_i18n_dialogs import localize_standard_dialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    app = get_test_application()
    def texts(dialog):
        return {_plain_label(w.text()) for typ in (QLabel, QAbstractButton)
                for w in dialog.findChildren(typ)} | {w.title() for w in dialog.findChildren(QGroupBox)}
    for code in ('de', 'es', 'ja', 'fa'):
        color = QColorDialog(QColor('#123456'))
        font = QFontDialog(QFont('Sans Serif', 13))
        try:
            color.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
            font.setOption(QFontDialog.FontDialogOption.DontUseNativeDialog, True)
            before_font = font.currentFont()
            localize_standard_dialog(color, 'QColorDialog', code)
            localize_standard_dialog(font, 'QFontDialog', code)
            color.show()
            font.show()
            app.processEvents()
            assert translate('standard.color_basic', code) in texts(color)
            assert translate('standard.red', code) in texts(color)
            assert translate('standard.font', code) in texts(font)
            assert translate('standard.effects', code) in texts(font)
            assert color.currentColor().name() == '#123456'
            assert font.currentFont() == before_font
            for dialog in (color, font):
                box = dialog.findChild(QDialogButtonBox)
                assert box.button(QDialogButtonBox.StandardButton.Cancel).text() == translate('qc.cancel', code)
        finally:
            dispose_widget(color)
            dispose_widget(font)
            collect_test_objects()


def test_real_qt_font_dialog_cancel_does_not_save():
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QMainWindow, QFontDialog, QLabel
    from main import TerminalWindow
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    app = get_test_application()
    host = QMainWindow()
    host.ui_language = 'es'
    host.terminal_font = QFont('Sans Serif', 13)
    original = QFont(host.terminal_font)
    tab = Mock()
    host.all_terminal_tabs = lambda: [(None, None, tab)]
    host.save_settings = Mock()
    errors = []
    def run(accept):
        def inspect():
            dialog = app.activeModalWidget()
            try:
                assert isinstance(dialog, QFontDialog)
                assert translate('standard.font','es') in {_plain_label(w.text()) for w in dialog.findChildren(QLabel)}
                selected = QFont(dialog.currentFont())
                selected.setPointSize(19)
                dialog.setCurrentFont(selected)
                (dialog.accept if accept else dialog.reject)()
            except BaseException as exc:
                errors.append(exc)
                if dialog is not None:
                    dialog.reject()
        QTimer.singleShot(0, inspect)
        TerminalWindow.show_font_dialog(host)
        if errors:
            raise errors.pop(0)
    try:
        run(False)
        assert host.terminal_font == original
        host.save_settings.assert_not_called()
        tab.set_terminal_font.assert_not_called()
        run(True)
        assert host.terminal_font.pointSize() == 19
        host.save_settings.assert_called_once_with()
        tab.set_terminal_font.assert_called_once_with(host.terminal_font)
    finally:
        dispose_widget(host)
        collect_test_objects()
