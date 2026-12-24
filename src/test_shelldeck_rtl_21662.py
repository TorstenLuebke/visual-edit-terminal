"""Pure RTL policy and offline help regression tests."""
import pytest
from shelldeck_i18n import LANGUAGES, text_direction, translate
from shelldeck_i18n_rtl_notes import RTL_NOTES
from shelldeck_help_center import HelpTopic, home_html, topic_html, results_html


@pytest.mark.parametrize('code', LANGUAGES)
def test_direction_and_help_coverage(code):
    assert text_direction(code) == ('rtl' if code in ('ar', 'fa') else 'ltr')
    assert RTL_NOTES[code] in translate('help.language_body', code)
    assert set(RTL_NOTES) == set(LANGUAGES)


def test_normalization_and_fallback_direction():
    assert text_direction(' FA ') == 'rtl'
    assert text_direction('invalid') == text_direction(None) == 'ltr'
    assert text_direction('pt_BR') == 'ltr'


@pytest.mark.parametrize('code', ('ar', 'fa'))
def test_help_mixed_content_and_fallback(code):
    topic = HelpTopic('mixed', 'Terminal', '- العربية فارسی `cd /tmp/123`\n- <script>', 'Erste Schritte')
    topics = (topic,)
    for html in (home_html(topics, language=code), topic_html(topic, topics, code), results_html(topics, '123', code)):
        assert "<body dir='rtl'>" in html
        assert '<script>' not in html
    html = topic_html(topic, topics, code)
    assert '<code>cd /tmp/123</code>' in html
    assert '&lt;script&gt;' in html
    fallback = topic_html(topic, topics, code, {'mixed'})
    assert "<div dir='ltr'>" in fallback and '[DE]' in fallback
    assert '<code>cd /tmp/123</code>' in fallback
    assert "<body dir='ltr'>" in topic_html(topic, topics, 'en')


@pytest.mark.parametrize('code', LANGUAGES)
def test_language_selector_tip_is_short_and_full_help_remains(code):
    from shelldeck_i18n_rtl_notes import POPUP_HELP_NOTES, LANGUAGE_CHOICE_TIPS
    tip = translate('tip.language_choice', code)
    body = translate('help.language_body', code)
    assert tip == LANGUAGE_CHOICE_TIPS[code]
    assert len(tip) < 100 and '\n' not in tip and 'F1' in tip
    assert POPUP_HELP_NOTES[code] in body and RTL_NOTES[code] in body
    assert len(body) > 10 * len(tip)
