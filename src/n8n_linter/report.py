"""Turns the results into text or JSON."""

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
    lines = []
    for issue in result.issues:
        where = f'"{issue.node}" ' if issue.node else ""
        lines.append(f"{label}: {issue.severity}: {where}{issue.message} [{issue.rule}]")
    return lines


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


FORMATS = {"text": as_text, "json": as_json}
