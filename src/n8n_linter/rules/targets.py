from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow


def missing_target(workflow: Workflow) -> Iterator[Issue]:
    """Editing an export by hand can leave connections to renamed or deleted nodes."""
    names = {n.name for n in workflow.nodes}
    # Two outputs can lead to the same node; dict.fromkeys drops repeats but keeps the order.
    links = dict.fromkeys((c.source, c.target) for c in workflow.connections)
    for source, target in links:
        if target not in names:
            yield Issue("missing-target", "error", f'connects to "{target}", which doesn\'t exist', source)
