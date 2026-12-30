from __future__ import annotations

from dataclasses import dataclass

SEVERITIES = ("error", "warning")


@dataclass(frozen=True)
class Issue:
    rule: str
    severity: str  # one of SEVERITIES
    message: str
    node: str | None = None
