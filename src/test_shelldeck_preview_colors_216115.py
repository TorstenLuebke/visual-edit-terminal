"""Color preview boundaries, escaped terminal data, saved opt-in and GUI contract."""
from types import SimpleNamespace
import pytest
from shelldeck_preview_colors import color_html, grid_color_rows
from shelldeck_tab_activity import preferences
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_tab_monitor import PREVIEW_COLOR_ROWS
from test_shelldeck_tab_monitor_216104 import monitor_gui


def test_escaped_color_html_and_background():
    value = color_html([[('<img src="file:///private">&', '#ff0000', '#0000ff'),
                         (' 日本語', '#ff0000', '#0000ff')]], '#ffffff', '#111111')
    assert '<img' not in value and '&lt;img' in value and '&amp;' in value
    assert '日本語' in value and 'color:#ff0000;background-color:#0000ff' in value
    assert value.count('<span') == 1
    assert 'url(' not in color_html([[('a', 'url(file:///private)', 'bad')]], '#ffffff', '#111111')
    assert value != color_html([[('<img src="file:///private">& 日本語', '#00ff00', '#0000ff')]], '#ffffff', '#111111')


def test_grid_color_bounds_reverse_and_wide_cells():
    def cell(char='A', fg='default', bg='default', reverse=False, continuation=False):
        return dict(char=char, fg=fg, bg=bg, reverse=reverse, continuation=continuation)
    data = [cell('日', '#ff0000', '#0000ff', True), cell(' ', continuation=True)] + [cell()] * 110
    calls = []
    model = SimpleNamespace(rows=35, row_cells=lambda y: calls.append(y) or data)
    color = lambda val: SimpleNamespace(name=lambda: val)
    result = grid_color_rows(model, lambda val, default: default if val=='default' else color(val), color('#ffffff'), color('#111111'))
    assert len(result) == len(calls) == 24
    assert len(result[0]) == 99 and result[0][0] == ('日', '#0000ff', '#ff0000')
    assert all(len(row) <= 100 for row in result)


@pytest.mark.parametrize('stored,expected', [(True,True),(False,False),(1,False),('true',False),(None,False)])
def test_color_opt_in(stored,expected):
    assert preferences({'preview_colors':stored})['preview_colors'] is expected
    assert not preferences()['preview_colors']


def test_localized_color_help():
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    topics = topics_from_plain_help(_help_text())
    assert set(PREVIEW_COLOR_ROWS) == set(LANGUAGES)
    for code, (label, help_text) in PREVIEW_COLOR_ROWS.items():
        assert translate('tabwatch.preview_colors',code) == label
        localized, fallback = localized_topics(topics,code)
        assert not fallback
        assert help_text in next(t.body for t in localized if t.key=='ansicht-menu')


def test_gui_color_preference_frame_and_classic_output(monitor_gui):
    owner, module, app = monitor_gui
    monitor = owner.monitor
    from PySide6.QtGui import QTextCharFormat, QColor
    target = owner.tabs.widget(1)
    target.output_area.clear()
    fmt = QTextCharFormat()
    fmt.setForeground(QColor('#ff0000')); fmt.setBackground(QColor('#0000ff'))
    cursor = target.output_area.textCursor(); cursor.insertText('<b>literal</b>',fmt)
    content = module.colored_preview_content(target)
    assert '&lt;b&gt;literal' in content and '#ff0000' in content and '#0000ff' in content
    assert not monitor.preview_colors_action.isEnabled()
    monitor.set_preferences({'preview':True,'preview_colors':True})
    assert monitor.preview_colors_action.isChecked() and monitor.preview_colors_action.isEnabled()
    assert not monitor._preview_timer.isActive()
    monitor._create_popup()
    assert 'border: 2px solid' in monitor._popup.styleSheet()
    monitor.set_preferences({'preview':False,'preview_colors':True})
    assert monitor._popup is None and not monitor.preview_colors_action.isEnabled()
    assert monitor.prefs['preview_colors'] and owner.tabs.currentIndex()==0


def test_gui_clear_checkbox_has_visible_states():
    pytest.importorskip('PySide6')
    from shelldeck_test_qt import get_test_application, dispose_widget
    from shelldeck_quick_commands_ui import QuickCommandDialog
    app = get_test_application()
    item = {'name':'Test','command':'pwd'}
    dialog = QuickCommandDialog(item,'bash')
    try:
        for box in (dialog.clear_before,dialog.confirm,dialog.use_precommand,dialog.number_label):
            assert 'QCheckBox::indicator:checked' in box.styleSheet()
            assert 'border: 2px solid' in box.styleSheet()
        assert not dialog.clear_before.isChecked()
        dialog.clear_before.click()
        assert dialog.result_command(item)['clear_before'] is True
        dialog.clear_before.click()
        assert not dialog.result_command(item).get('clear_before')
    finally:
        dispose_widget(dialog)
