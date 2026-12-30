from __future__ import annotations

import argparse
import sys
from pathlib import Path

from n8n_linter import __version__
from n8n_linter.files import json_files
from n8n_linter.rules import run_rules
from n8n_linter.workflow import NotAWorkflow, Workflow, WorkflowError, load


def main(argv: list[str] | None = None) -> int:
    """Returns 0 if no errors were found, 1 if there were, 2 if a file couldn't be read."""
    parser = argparse.ArgumentParser(prog="n8n-lint", description="Check exported n8n workflows.")
    parser.add_argument("paths", nargs="+", type=Path, help="workflow JSON files, or folders to search for them")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    return max(_check_folder(path) if path.is_dir() else _check_file(path) for path in args.paths)


def _check_folder(folder: Path) -> int:
    results = [_check_file(path, in_folder=True) for path in json_files(folder)]
    exit_codes = [code for code in results if code is not None]
    if not exit_codes:
        print(f"{folder}: no workflow files found", file=sys.stderr)
        return 2
    return max(exit_codes)


def _check_file(path: Path, in_folder: bool = False) -> int | None:
    """Prints the problems and returns the exit code, or None if the file was skipped."""
    try:
        workflows = load(path)
    except (OSError, WorkflowError) as error:
        if in_folder and isinstance(error, NotAWorkflow):
            return None  # folders often hold other JSON, like package.json
        print(f"{path}: {error}", file=sys.stderr)
        return 2
    if len(workflows) == 1:
        return _check_workflow(workflows[0], str(path))
    return max(_check_workflow(workflow, f"{path} ({workflow.name})") for workflow in workflows)


def _check_workflow(workflow: Workflow, label: str) -> int:
    issues = run_rules(workflow)
    for issue in issues:
        where = f'"{issue.node}" ' if issue.node else ""
        print(f"{label}: {issue.severity}: {where}{issue.message} [{issue.rule}]")
    if not issues:
        print(f"{label}: no problems found")
    return 1 if any(i.severity == "error" for i in issues) else 0
