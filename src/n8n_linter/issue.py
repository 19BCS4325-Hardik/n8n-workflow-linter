from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Issue:
    rule: str
    severity: str  # "error" or "warning"
    message: str
    node: str | None = None
