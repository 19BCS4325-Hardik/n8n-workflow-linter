from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow


def disconnected_node(workflow: Workflow) -> Iterator[Issue]:
    """A node with no connections never runs as part of the workflow."""
    linked = {name for c in workflow.connections for name in (c.source, c.target)}
    nodes = [n for n in workflow.nodes if not n.is_note]
    if len(nodes) < 2:
        return
    for node in nodes:
        if node.name not in linked and not node.disabled:
            yield Issue("disconnected-node", "warning", "is not connected to anything", node.name)
