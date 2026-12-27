from __future__ import annotations

from collections import Counter
from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow


def duplicate_node_name(workflow: Workflow) -> Iterator[Issue]:
    """n8n looks nodes up by name, so connections and expressions can't tell two apart."""
    for name, count in Counter(n.name for n in workflow.nodes).items():
        if count > 1:
            yield Issue("duplicate-node-name", "error", f"is the name of {count} nodes", name)
