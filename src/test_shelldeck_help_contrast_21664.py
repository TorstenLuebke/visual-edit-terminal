"""Theme contrast and offline help invariants (no Qt dependency)."""
from itertools import product
import pytest
from shelldeck_help_center import (HelpTopic, help_link_color, relative_luminance,
                                  home_html, topic_html, results_html)
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_rtl_notes import HELP_LINK_NOTES


def test_link_contrast_across_rgb_backgrounds():
    for bg in product(range(0, 256, 17), repeat=3):
        fg = help_link_color(bg)
        a, b = sorted((relative_luminance(bg), relative_luminance(fg)))
        assert (b + 0.05) / (a + 0.05) >= 4.5, (bg, fg)
    assert help_link_color((24, 24, 24)) == (141, 207, 255)
    assert help_link_color((255, 255, 255)) == (0, 85, 155)


@pytest.mark.parametrize('code', LANGUAGES)
def test_help_markup_and_all_locales(code):
    assert set(HELP_LINK_NOTES) == set(LANGUAGES)
    assert HELP_LINK_NOTES[code] in translate('help.language_body', code)
    topic = HelpTopic('one', 'ShellDeck', '- `cd /tmp`', 'Erste Schritte')
    topics = (topic,)
    for html in (home_html(topics, language=code), topic_html(topic, topics, code),
                 results_html(topics, 'ShellDeck', code)):
        assert 'text-decoration: underline' in html
        assert '#218cdc' not in html
        assert '#8996a0' not in html
        assert 'help://' in html
    assert '<code>cd /tmp</code>' in topic_html(topic, topics, code)
