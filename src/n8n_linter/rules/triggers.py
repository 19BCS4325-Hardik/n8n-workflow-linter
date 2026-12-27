from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow


def no_trigger(workflow: Workflow) -> Iterator[Issue]:
    """Without a trigger nothing starts the workflow. A disabled trigger doesn't count."""
    has_nodes = any(not n.is_note for n in workflow.nodes)
    if has_nodes and not any(n.is_trigger and not n.disabled for n in workflow.nodes):
        yield Issue("no-trigger", "warning", "no active trigger node, so nothing starts this workflow")
