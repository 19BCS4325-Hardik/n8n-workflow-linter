"""Checks the command that pre-commit runs. It adds the names of the changed JSON files at the end."""

import re
import shlex
from pathlib import Path

from n8n_linter.cli import main

ROOT = Path(__file__).parent.parent
EXAMPLES = ROOT / "examples"


def run_hook(*arguments):
    hook = (ROOT / ".pre-commit-hooks.yaml").read_text(encoding="utf-8")
    (entry,) = re.findall(r"^  entry: (.+)$", hook, re.M)
    program, *options = shlex.split(entry)
    assert program == "n8n-lint"
    return main([*options, *map(str, arguments)])


def test_hook_passes_clean_workflows_and_other_json(tmp_path):
    other = tmp_path / "package.json"
    other.write_text('{"name": "not a workflow"}')
    assert run_hook(other, EXAMPLES / "support-tickets.json") == 0


def test_hook_stops_a_commit_with_errors():
    assert run_hook(EXAMPLES / "support-tickets-with-problems.json") == 1


def test_hook_accepts_more_options():
    assert run_hook("--select", "pinned-data", EXAMPLES / "support-tickets-with-problems.json") == 0
    assert run_hook("--select", "pinned-data", "--strict", EXAMPLES / "support-tickets-with-problems.json") == 1
