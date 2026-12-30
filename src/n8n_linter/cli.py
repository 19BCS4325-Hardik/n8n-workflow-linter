from __future__ import annotations

import argparse
import sys
from pathlib import Path

from n8n_linter import __version__
from n8n_linter.files import json_files
from n8n_linter.report import FORMATS, Result
from n8n_linter.rules import run_rules
from n8n_linter.workflow import NotAWorkflow, WorkflowError, load


def main(argv: list[str] | None = None) -> int:
    """Returns 0 if no errors were found, 1 if there were, 2 if a file couldn't be read."""
    parser = argparse.ArgumentParser(prog="n8n-lint", description="Check exported n8n workflows.")
    parser.add_argument("paths", nargs="+", type=Path, help="workflow JSON files, or folders to search for them")
    parser.add_argument("--format", choices=FORMATS, default="text", help="how to show the results (default: text)")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)

    results, failures = _check_paths(args.paths)
    output = FORMATS[args.format](results)
    if output:
        print(output)
    # Failures go to stderr, so that stdout is always valid JSON with --format json.
    for failure in failures:
        print(failure, file=sys.stderr)
    if failures:
        return 2
    return 1 if any(i.severity == "error" for r in results for i in r.issues) else 0


def _check_paths(paths: list[Path]) -> tuple[list[Result], list[str]]:
    """The results, and a message for everything that couldn't be checked."""
    results: list[Result] = []
    failures: list[str] = []
    for path in paths:
        if path.is_dir():
            _check_folder(path, results, failures)
        else:
            _check_file(path, results, failures)
    return results, failures


def _check_folder(folder: Path, results: list[Result], failures: list[str]) -> None:
    before = len(results) + len(failures)
    for path in json_files(folder):
        _check_file(path, results, failures, in_folder=True)
    if len(results) + len(failures) == before:
        failures.append(f"{folder}: no workflow files found")


def _check_file(path: Path, results: list[Result], failures: list[str], in_folder: bool = False) -> None:
    try:
        workflows = load(path)
    except (OSError, WorkflowError) as error:
        # Folders often hold other JSON, like package.json.
        if not (in_folder and isinstance(error, NotAWorkflow)):
            failures.append(f"{path}: {error}")
        return
    in_list = len(workflows) > 1
    results.extend(Result(path, workflow.name, run_rules(workflow), in_list) for workflow in workflows)
