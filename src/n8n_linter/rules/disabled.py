from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow


def disabled_node(workflow: Workflow) -> Iterator[Issue]:
    """Disabled nodes are often left over from testing and easy to miss in a review."""
    for node in workflow.nodes:
        if node.disabled and not node.is_note:
            yield Issue("disabled-node", "warning", "is disabled, so n8n skips it", node.name)
