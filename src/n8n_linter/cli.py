from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from functools import partial
from pathlib import Path

from n8n_linter import __version__
from n8n_linter.files import json_files
from n8n_linter.issue import Issue
from n8n_linter.report import FORMATS, Result
from n8n_linter.rules import DESCRIPTIONS, RULES, run_rules
from n8n_linter.settings import SettingsError, load_settings
from n8n_linter.workflow import NotAWorkflow, Workflow, WorkflowError, load

Check = Callable[[Workflow], list[Issue]]


def main(argv: list[str] | None = None) -> int:
    """Returns 0 if the check passed, 1 if it found errors, 2 if a file couldn't be read or used."""
    parser = argparse.ArgumentParser(prog="n8n-lint", description="Check exported n8n workflows.")
    parser.add_argument("paths", nargs="+", type=Path, help="workflow JSON files, or folders to search for them")
    parser.add_argument("--format", choices=FORMATS, default="text", help="how to show the results (default: text)")
    parser.add_argument(
        "--select", action="extend", type=_rule_names, metavar="RULES", help="only use these rules, separated by commas"
    )
    parser.add_argument(
        "--ignore", action="extend", type=_rule_names, metavar="RULES", help="leave out these rules, separated by commas"
    )
    parser.add_argument("--strict", action="store_true", help="fail on warnings too, not only on errors")
    parser.add_argument(
        "--skip-other-json", action="store_true", help="skip JSON files that aren't workflows, even if named directly"
    )
    parser.add_argument("--list-rules", action=_ListRules, help="show every rule with a short description and exit")
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}", help="show the version and exit"
    )
    args = parser.parse_args(argv)

    try:
        settings = load_settings(Path())
    except SettingsError as error:
        print(error, file=sys.stderr)
        return 2
    rules = _choose_rules(args.select, args.ignore, settings.ignore)
    if not rules:
        parser.error("no rules left to check")

    check = partial(run_rules, rules=rules, severities=settings.severity)
    results, failures = _check_paths(args.paths, check, args.skip_other_json)
    output = FORMATS[args.format](results)
    if output:
        print(output)
    # Failures go to stderr, so that stdout is always valid JSON with --format json.
    for failure in failures:
        print(failure, file=sys.stderr)
    if failures:
        return 2
    return 1 if _has_failing_issue(results, args.strict) else 0


class _ListRules(argparse.Action):
    """Prints the rules and exits while the options are still being read, so no path is needed."""

    def __init__(self, option_strings: list[str], dest: str, help: str | None = None) -> None:
        super().__init__(option_strings, dest, nargs=0, help=help)

    def __call__(self, parser: argparse.ArgumentParser, *_: object) -> None:
        width = max(map(len, RULES))
        for name in RULES:
            print(f"{name:{width}}  {DESCRIPTIONS[name]}")
        parser.exit()


def _has_failing_issue(results: list[Result], strict: bool) -> bool:
    return any(strict or issue.severity == "error" for result in results for issue in result.issues)


def _rule_names(text: str) -> list[str]:
    names = [name.strip() for name in text.split(",")]
    for name in names:
        if name not in RULES:
            raise argparse.ArgumentTypeError(f'unknown rule "{name}" (choose from {", ".join(RULES)})')
    return names


def _choose_rules(select: list[str] | None, ignore: list[str] | None, ignored_in_file: tuple[str, ...]) -> set[str]:
    """Naming a rule in --select turns it on, even if the settings file ignores it."""
    chosen = set(select) if select else set(RULES) - set(ignored_in_file)
    return chosen - set(ignore or ())


def _check_paths(paths: list[Path], check: Check, skip_other_json: bool) -> tuple[list[Result], list[str]]:
    """The results, and a message for everything that couldn't be checked."""
    results: list[Result] = []
    failures: list[str] = []
    for path in paths:
        if path.is_dir():
            _check_folder(path, check, results, failures)
        else:
            _check_file(path, check, results, failures, skip_other_json)
    return results, failures


def _check_folder(folder: Path, check: Check, results: list[Result], failures: list[str]) -> None:
    before = len(results) + len(failures)
    for path in json_files(folder):
        _check_file(path, check, results, failures, skip_other_json=True)
    if len(results) + len(failures) == before:
        failures.append(f"{folder}: no workflow files found")


def _check_file(
    path: Path, check: Check, results: list[Result], failures: list[str], skip_other_json: bool
) -> None:
    try:
        workflows = load(path)
    except (OSError, WorkflowError) as error:
        # Folders often hold other JSON, like package.json.
        if not (skip_other_json and isinstance(error, NotAWorkflow)):
            failures.append(f"{path}: {error}")
        return
    in_list = len(workflows) > 1
    results.extend(Result(path, workflow.name, check(workflow), in_list) for workflow in workflows)
