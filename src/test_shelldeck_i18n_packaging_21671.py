"""Package metadata parity and isolated POSIX launcher tests (no installation)."""
import configparser
import os
from pathlib import Path
import re
import shutil
import subprocess

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_packaging import DESKTOP_LOCALES, INSTALLER_ALIASES, PACKAGING_ROWS

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / 'packaging/linux/shelldeck.desktop'
WRAPPER = ROOT / 'packaging/linux/shelldeck'
INSTALLER = ROOT / 'packaging/windows/shelldeck_explorer_integration.iss'


def test_coverage_and_no_conflicting_language_aliases():
    assert set(PACKAGING_ROWS) == set(DESKTOP_LOCALES) == set(INSTALLER_ALIASES) == set(LANGUAGES)
    aliases = [alias for group in INSTALLER_ALIASES.values() for alias in group]
    tags = [tag for group in DESKTOP_LOCALES.values() for tag in group]
    assert len(aliases) == len(set(aliases))
    assert len(tags) == len(set(tags))
    assert DESKTOP_LOCALES['br'] == ('pt_BR',)
    assert 'br' not in tags  # Breton is not Brazilian Portuguese.
    assert 'zh_TW' not in tags


@pytest.mark.parametrize('code', LANGUAGES)
def test_desktop_and_help_translations(code):
    desktop = configparser.ConfigParser(interpolation=None, strict=True)
    desktop.optionxform = str
    desktop.read(DESKTOP, encoding='utf-8')
    main, action = desktop['Desktop Entry'], desktop['Desktop Action NewWindow']
    generic, comment, new, keywords, *_, help_note = PACKAGING_ROWS[code]
    for tag in DESKTOP_LOCALES[code]:
        assert main[f'GenericName[{tag}]'] == generic
        assert main[f'Comment[{tag}]'] == comment
        assert main[f'Keywords[{tag}]'] == keywords
        assert action[f'Name[{tag}]'] == new
    assert keywords.endswith(';') and len(keywords.split(';')) == 5
    assert main['Name'] == 'ShellDeck Terminal'
    assert main['Exec'] == action['Exec'] == 'shelldeck'
    assert main['Terminal'] == 'false' and main['Icon'] == 'shelldeck'
    assert main['Actions'] == 'NewWindow;'
    assert help_note in translate('help.language_body', code)


@pytest.mark.parametrize('code', LANGUAGES)
def test_installer_message_and_language_mapping(code):
    script = INSTALLER.read_text(encoding='utf-8')
    pairs = re.findall(r'^(ShellDeckExplorer\w+)=([^\n]+)$', script, re.M)
    messages = dict(pairs)
    assert len(pairs) == len(messages)
    row = PACKAGING_ROWS[code]
    for key, value in zip(('Label', 'Task', 'Drives', 'Group'),
                          (translate('integration.win_label', code), *row[4:7])):
        assert messages[f'ShellDeckExplorer{key}_{code}'] == value
    assert len(messages) == 4 * len(LANGUAGES)
    pattern = r"(?:if|else if) (.+?) then Lang := '" + code + r"'$"
    match = re.search(pattern, script, re.M)
    assert match
    assert tuple(re.findall(r"\(Lang = '([^']+)'\)", match.group(1))) == INSTALLER_ALIASES[code]
    assert "else Lang := 'de';" in script
    assert "Lang := Lowercase(ActiveLanguage);" in script
    assert "Result := CustomMessage('ShellDeckExplorer' + Param + '_' + Lang);" in script


def test_installer_scope_commands_and_optional_tasks():
    text = INSTALLER.read_text(encoding='utf-8')
    tasks = [line for line in text.splitlines() if line.startswith('Name: ')]
    assert tasks == [
        'Name: "shelldeck_explorer"; Description: "{code:ShellDeckInstallerText|Task}"; GroupDescription: "{code:ShellDeckInstallerText|Group}"; Flags: unchecked',
        'Name: "shelldeck_explorer_drives"; Description: "{code:ShellDeckInstallerText|Drives}"; GroupDescription: "{code:ShellDeckInstallerText|Group}"; Flags: unchecked',
    ]
    entries = [line for line in text.splitlines() if line.startswith('Root:')]
    assert len(entries) == 9
    for i, (path, arg, task) in enumerate((
        (r'Directory\shell\ShellDeck', '%1', 'shelldeck_explorer'),
        (r'Directory\Background\shell\ShellDeck', '%V', 'shelldeck_explorer'),
        (r'Drive\shell\ShellDeck', '%V', 'shelldeck_explorer_drives'),
    )):
        prefix = 'Root: HKCU; Subkey: "Software\\Classes\\' + path
        assert entries[i*3] == prefix + '"; ValueType: string; ValueData: "{code:ShellDeckInstallerText|Label}"; Flags: uninsdeletekey; Tasks: ' + task
        assert entries[i*3+1] == prefix + '"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\\ShellDeck.exe"",0"; Tasks: ' + task
        assert entries[i*3+2] == prefix + '\\command"; ValueType: string; ValueData: """{app}\\ShellDeck.exe"" --working-directory ""' + arg + '"""; Tasks: ' + task
    code = text.split('[Code]', 1)[1]
    assert not re.search(r'\b(?:RegWrite\w*|RegDelete\w*|Exec|ShellExec|DeleteFile)\b', code)


@pytest.fixture
def isolated_wrapper(tmp_path):
    if os.name != 'posix' or not shutil.which('sh'):
        pytest.skip('POSIX launcher runtime requires sh')
    # Redirect only fixed installation roots in a temporary copy. Never run or
    # modify an actual installed ShellDeck, irrespective of test machine state.
    content = WRAPPER.read_text(encoding='utf-8')
    for prefix in ('/usr/lib/shelldeck', '/usr/share/shelldeck', '/opt/shelldeck'):
        content = content.replace(prefix, str(tmp_path) + prefix)
    path = tmp_path / 'launcher'
    path.write_text(content, encoding='utf-8')
    subprocess.run(['sh', '-n', str(path)], check=True)
    return path


def run_launcher(path, *args, **locale):
    env = {key: value for key, value in os.environ.items()
           if key not in ('LC_ALL', 'LC_MESSAGES', 'LANG', 'LANGUAGE')}
    env.update(locale)
    return subprocess.run(['sh', str(path), *args], env=env, capture_output=True, timeout=5)


@pytest.mark.parametrize('code', LANGUAGES)
def test_missing_program_diagnostic_in_system_locale(isolated_wrapper, code):
    locale = DESKTOP_LOCALES[code][0] + '.UTF-8'
    result = run_launcher(isolated_wrapper, LANG=locale)
    assert result.returncode == 1
    assert result.stdout == b''
    assert result.stderr.decode('utf-8') == PACKAGING_ROWS[code][7] + '\n'


@pytest.mark.parametrize('locale,expected', [
    ({'LC_ALL': 'fa_IR.UTF-8', 'LC_MESSAGES': 'ar_EG', 'LANG': 'en_US'}, 'fa'),
    ({'LC_ALL': '', 'LC_MESSAGES': 'fr_FR.UTF-8@euro', 'LANG': 'en_US'}, 'fr'),
    ({'LANG': 'zh_SG.UTF-8'}, 'zh'), ({'LANG': 'pt_BR.UTF-8'}, 'br'),
    ({'LANG': 'br_FR.UTF-8'}, 'de'), ({'LANG': 'pt_PT.UTF-8'}, 'de'),
    ({'LANG': 'zh_TW.UTF-8'}, 'de'), ({'LANG': 'C'}, 'de'), ({}, 'de'),
])
def test_locale_precedence_and_unsupported_fallback(isolated_wrapper, locale, expected):
    result = run_launcher(isolated_wrapper, **locale)
    assert result.returncode == 1
    assert result.stderr.decode('utf-8') == PACKAGING_ROWS[expected][7] + '\n'


def test_binary_priority_and_argv_preservation(isolated_wrapper):
    root = isolated_wrapper.parent
    args = ('--working-directory', '/some path/日本語', '-e', 'printf', 'two words', 'a;b', '')
    for relative in ('opt/shelldeck/shelldeck', 'usr/lib/shelldeck/ShellDeck'):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('#!/bin/sh\nprintf "%s\\n" ' + repr(relative) + '\nprintf "%s\\n" "$@"\nexit 23\n', encoding='utf-8')
        target.chmod(0o755)
    result = run_launcher(isolated_wrapper, *args, LANG='fa_IR.UTF-8')
    assert result.returncode == 23 and result.stderr == b''
    assert result.stdout.decode('utf-8').splitlines() == ['usr/lib/shelldeck/ShellDeck', *args]


def test_python_fallback_preserves_arguments(isolated_wrapper):
    target = isolated_wrapper.parent / 'usr/share/shelldeck/src/main.py'
    target.parent.mkdir(parents=True)
    target.write_text('import sys, json\nprint(json.dumps(sys.argv[1:]))\nraise SystemExit(19)\n', encoding='utf-8')
    args = ('-e', 'a b', '--literal', 'فارسی', '')
    result = run_launcher(isolated_wrapper, *args, LANG='ar_EG.UTF-8')
    import json
    assert result.returncode == 19 and result.stderr == b''
    assert json.loads(result.stdout) == list(args)
