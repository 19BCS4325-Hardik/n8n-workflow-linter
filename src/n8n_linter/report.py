"""Turns the results into text, JSON or GitHub annotations."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from n8n_linter.issue import SEVERITIES, Issue


@dataclass(frozen=True)
class Result:
    """The problems found in one workflow."""

    path: Path
    workflow: str
    issues: list[Issue]
    in_list: bool = False  # the file holds other workflows too


def as_text(results: list[Result]) -> str:
    if not results:
        return ""
    lines = [line for result in results for line in _text_lines(result)]
    return "\n".join([*lines, _summary(results)])


def _summary(results: list[Result]) -> str:
    counts = Counter(issue.severity for result in results for issue in result.issues)
    problems = ", ".join(_count(counts[severity], severity) for severity in SEVERITIES)
    return f"{problems} in {_count(len(results), 'workflow')}"


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def _text_lines(result: Result) -> list[str]:
    label = f"{result.path} ({result.workflow})" if result.in_list else str(result.path)
    if not result.issues:
        return [f"{label}: no problems found"]
    return [f"{label}: {issue.severity}: {_describe(issue)} [{issue.rule}]" for issue in result.issues]


def _describe(issue: Issue) -> str:
    return f'"{issue.node}" {issue.message}' if issue.node else issue.message


def as_json(results: list[Result]) -> str:
    """One flat list of problems, so scripts can filter it without digging."""
    problems = [
        {
            "file": str(result.path),
            "workflow": result.workflow,
            "node": issue.node,
            "rule": issue.rule,
            "severity": issue.severity,
            "message": issue.message,
        }
        for result in results
        for issue in result.issues
    ]
    return json.dumps(problems, indent=2)


def as_github(results: list[Result]) -> str:
    """Commands that GitHub Actions reads from the log and shows as annotations on the files."""
    if not results:
        return ""
    lines = [_annotation(result, issue) for result in results for issue in result.issues]
    return "\n".join([*lines, _summary(results)])


def _annotation(result: Result, issue: Issue) -> str:
    # The severities have the same names as GitHub's commands.
    file = _escape_property(result.path.as_posix())
    workflow = f"{result.workflow}: " if result.in_list else ""
    message = _escape(f"{workflow}{_describe(issue)}")
    return f"::{issue.severity} file={file},title={_escape_property(issue.rule)}::{message}"


def _escape(text: str) -> str:
    """A line break would end the command early. "%" goes first, so the other codes aren't escaped again."""
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _escape_property(text: str) -> str:
    """Colons and commas separate the parts of a command, so they can't appear inside one."""
    return _escape(text).replace(":", "%3A").replace(",", "%2C")


FORMATS = {"text": as_text, "json": as_json, "github": as_github}
