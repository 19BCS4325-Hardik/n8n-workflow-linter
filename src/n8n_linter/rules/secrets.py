from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow

SECRET_NAME = re.compile(r"(api[-_ ]?key|authorization|password|secret|access[-_ ]?token)$", re.I)


def hardcoded_secret(workflow: Workflow) -> Iterator[Issue]:
    """Secrets belong in n8n credentials: exports are shared as plain text."""
    for node in workflow.nodes:
        for name in _secret_fields(node.parameters):
            # The value is left out on purpose, so it can't leak into CI logs.
            yield Issue("hardcoded-secret", "error", f'has a hardcoded value in "{name}"', node.name)


def _secret_fields(value: Any) -> Iterator[str]:
    if isinstance(value, dict):
        # Headers and query parameters are stored as {"name": ..., "value": ...}.
        if _is_secret(value.get("name"), value.get("value")):
            yield value["name"]
        for key, child in value.items():
            if _is_secret(key, child):
                yield key
            else:
                yield from _secret_fields(child)
    elif isinstance(value, list):
        for child in value:
            yield from _secret_fields(child)


def _is_secret(name: Any, value: Any) -> bool:
    if not isinstance(name, str) or not isinstance(value, str) or not value.strip():
        return False
    is_expression = value.startswith("=") and "{{" in value
    return bool(SECRET_NAME.search(name)) and not is_expression
