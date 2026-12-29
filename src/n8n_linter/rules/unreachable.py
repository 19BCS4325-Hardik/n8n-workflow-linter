from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow


def unreachable_node(workflow: Workflow) -> Iterator[Issue]:
    """Nodes can be connected to each other and still never run, if no trigger leads to them."""
    triggers = {n.name for n in workflow.nodes if n.is_trigger and not n.disabled}
    if not triggers:
        return  # no-trigger already covers the whole workflow
    linked = {name for c in workflow.connections for name in (c.source, c.target)}
    reached = _reachable(workflow, triggers)
    for node in workflow.nodes:
        if node.name in linked - reached and not node.is_note and not node.disabled:
            yield Issue("unreachable-node", "warning", "never runs, because no active trigger leads to it", node.name)


def _reachable(workflow: Workflow, start: set[str]) -> set[str]:
    """Every node that runs when the start nodes do. Disabled nodes pass their input on."""
    next_nodes = defaultdict(set)
    for c in workflow.connections:
        # Models, memory and tools connect to their agent, but it is the agent that runs them.
        source, target = (c.source, c.target) if c.kind == "main" else (c.target, c.source)
        next_nodes[source].add(target)
    reached = set(start)
    waiting = list(start)
    while waiting:
        new = next_nodes[waiting.pop()] - reached
        reached |= new
        waiting.extend(new)
    return reached
