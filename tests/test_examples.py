"""Runs the commands shown in the examples folder, so its README can't drift from the code."""

import json
import re
from pathlib import Path

import pytest

from n8n_linter.cli import main

EXAMPLES = Path(__file__).parent.parent / "examples"
README = (EXAMPLES / "README.md").read_text(encoding="utf-8")
COMMANDS = re.findall(r"^```console\n\$ n8n-lint (.+?)\n(.*?)^```$", README, re.M | re.S)


@pytest.mark.parametrize(("arguments", "expected"), COMMANDS)
def test_command_gives_the_shown_output(arguments, expected, monkeypatch, capsys):
    monkeypatch.chdir(EXAMPLES)
    assert main(arguments.split()) == (1 if "error:" in expected else 0)
    assert capsys.readouterr().out == expected


def test_readme_lists_and_runs_every_example():
    names = {path.name for path in EXAMPLES.glob("*.json")}
    assert set(re.findall(r"^\| \[`(.+?)`\]\(\1\)", README, re.M)) == names
    assert {name for arguments, _ in COMMANDS for name in arguments.split()} == names


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.json")), ids=lambda path: path.name)
def test_nodes_have_the_fields_n8n_needs_to_import_them(path):
    for node in json.loads(path.read_text(encoding="utf-8"))["nodes"]:
        assert {"id", "name", "type", "typeVersion", "position", "parameters"} <= set(node)
