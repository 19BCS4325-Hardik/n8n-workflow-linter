import json

import pytest

from n8n_linter.settings import FILE_NAME, Settings, SettingsError, load_settings


def test_reads_ignore_and_severity(tmp_path):
    text = '{"ignore": ["pinned-data"], "severity": {"no-trigger": "error"}}'
    (tmp_path / FILE_NAME).write_text(text)
    assert load_settings(tmp_path) == Settings(("pinned-data",), {"no-trigger": "error"})


def test_defaults_without_a_file(tmp_path):
    assert load_settings(tmp_path) == Settings()


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ([], "expected a JSON object"),
        ({"ignored": []}, 'unknown setting "ignored"'),
        ({"ignore": "pinned-data"}, '"ignore" must be a list'),
        ({"ignore": [["pinned-data"]]}, '"ignore" must be a list'),
        ({"ignore": ["pined-data"]}, 'unknown rule "pined-data"'),
        ({"severity": ["no-trigger"]}, '"severity" must be an object'),
        ({"severity": {"no-triger": "error"}}, 'unknown rule "no-triger"'),
        ({"severity": {"no-trigger": "off"}}, 'the severity of "no-trigger" must be'),
        ({"severity": {"no-trigger": ["error"]}}, 'the severity of "no-trigger" must be'),
    ],
)
def test_rejects_wrong_settings(tmp_path, data, message):
    (tmp_path / FILE_NAME).write_text(json.dumps(data))
    with pytest.raises(SettingsError) as caught:
        load_settings(tmp_path)
    assert FILE_NAME in str(caught.value) and message in str(caught.value)


def test_rejects_broken_json(tmp_path):
    (tmp_path / FILE_NAME).write_text("{")
    with pytest.raises(SettingsError, match="not valid JSON"):
        load_settings(tmp_path)
