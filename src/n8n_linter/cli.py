from __future__ import annotations

import argparse
import sys
from pathlib import Path

from n8n_linter import __version__
from n8n_linter.rules import run_rules
from n8n_linter.workflow import WorkflowError, load


def main(argv: list[str] | None = None) -> int:
    """Returns 0 if no errors were found, 1 if there were, 2 if a file couldn't be read."""
    parser = argparse.ArgumentParser(prog="n8n-lint", description="Check exported n8n workflows.")
    parser.add_argument("files", nargs="+", type=Path, help="workflow JSON files")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)

    exit_code = 0
    for path in args.files:
        try:
            issues = run_rules(load(path))
        except (OSError, WorkflowError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            exit_code = 2
            continue
        for issue in issues:
            where = f'"{issue.node}" ' if issue.node else ""
            print(f"{path}: {issue.severity}: {where}{issue.message} [{issue.rule}]")
        if not issues:
            print(f"{path}: no problems found")
        if exit_code == 0 and any(i.severity == "error" for i in issues):
            exit_code = 1
    return exit_code
