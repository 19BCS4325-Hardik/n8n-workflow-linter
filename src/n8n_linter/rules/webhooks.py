from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Node, Workflow

WEBHOOK = "n8n-nodes-base.webhook"


def webhook_no_auth(workflow: Workflow) -> Iterator[Issue]:
    """Anyone who learns the address of an open webhook can start the workflow."""
    for node in workflow.nodes:
        if node.type == WEBHOOK and not node.disabled and not _is_protected(node):
            yield Issue("webhook-no-auth", "warning", "accepts requests from anyone, without authentication", node.name)


def _is_protected(node: Node) -> bool:
    # "none" is the default, and n8n leaves default values out of the export.
    if node.parameters.get("authentication", "none") != "none":
        return True
    options = node.parameters.get("options") or {}
    return bool(options.get("ipWhitelist"))  # shown as "IP(s) Allowlist" in n8n
