from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Node, Workflow

HTTP_REQUEST = "n8n-nodes-base.httpRequest"
# Sending these twice has the same effect as sending them once. A repeated POST or
# PATCH can create or change something twice, so retrying those is left to the author.
REPEATABLE_METHODS = {"GET", "HEAD", "OPTIONS", "PUT", "DELETE"}


def http_no_retry(workflow: Workflow) -> Iterator[Issue]:
    """Requests fail for short-lived reasons, and one retry is often enough."""
    for node in workflow.nodes:
        if node.type != HTTP_REQUEST or node.disabled or node.retry_on_fail:
            continue
        if _method(node) in REPEATABLE_METHODS:
            yield Issue("http-no-retry", "warning", "doesn't retry when the request fails", node.name)


def _method(node: Node) -> str:
    # Versions 1 and 2 of the node call it "requestMethod". GET is the default,
    # and n8n leaves default values out of the export.
    return node.parameters.get("method") or node.parameters.get("requestMethod") or "GET"
