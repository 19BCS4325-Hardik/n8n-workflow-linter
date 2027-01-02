"""Checks that the version is the same everywhere and that the changelog is up to date."""

import re
from importlib.metadata import version
from pathlib import Path

import pytest

from n8n_linter import __version__
from n8n_linter.cli import main
from n8n_linter.rules import RULES

CHANGELOG = (Path(__file__).parent.parent / "CHANGELOG.md").read_text(encoding="utf-8")


def test_installed_package_has_the_version_from_the_code():
    assert version("n8n-workflow-linter") == __version__


def test_version_option_shows_the_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out == f"n8n-lint {__version__}\n"


def test_newest_changelog_entry_is_the_current_version():
    newest, _date = re.findall(r"^## (\S+) \((\d{4}-\d{2}-\d{2})\)$", CHANGELOG, re.M)[0]
    assert newest == __version__


@pytest.mark.parametrize("rule", RULES)
def test_changelog_mentions_every_rule(rule):
    assert f"`{rule}`" in CHANGELOG
