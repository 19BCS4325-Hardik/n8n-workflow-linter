"""Every rule is a function that takes a Workflow and yields Issues."""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import replace

from n8n_linter.issue import Issue
from n8n_linter.rules.disabled import disabled_node
from n8n_linter.rules.disconnected import disconnected_node
from n8n_linter.rules.duplicates import duplicate_node_name
from n8n_linter.rules.errors import no_error_workflow
from n8n_linter.rules.http import http_no_retry
from n8n_linter.rules.names import default_node_name
from n8n_linter.rules.pinned import pinned_data
from n8n_linter.rules.references import unknown_node_reference
from n8n_linter.rules.secrets import hardcoded_secret
from n8n_linter.rules.targets import missing_target
from n8n_linter.rules.triggers import no_trigger
from n8n_linter.rules.unreachable import unreachable_node
from n8n_linter.rules.urls import insecure_url
from n8n_linter.rules.webhooks import webhook_no_auth
from n8n_linter.workflow import Workflow

# The names users see in the results and pass to --select and --ignore.
RULES = {
    "disconnected-node": disconnected_node,
    "hardcoded-secret": hardcoded_secret,
    "duplicate-node-name": duplicate_node_name,
    "missing-target": missing_target,
    "no-trigger": no_trigger,
    "no-error-workflow": no_error_workflow,
    "http-no-retry": http_no_retry,
    "insecure-url": insecure_url,
    "webhook-no-auth": webhook_no_auth,
    "disabled-node": disabled_node,
    "default-node-name": default_node_name,
    "unreachable-node": unreachable_node,
    "unknown-node-reference": unknown_node_reference,
    "pinned-data": pinned_data,
}


def run_rules(
    workflow: Workflow, rules: Collection[str] = tuple(RULES), severities: Mapping[str, str] | None = None
) -> list[Issue]:
    """Runs the chosen rules. severities replaces the normal severity of the rules it names."""
    issues = [issue for name, rule in RULES.items() if name in rules for issue in rule(workflow)]
    return [replace(issue, severity=(severities or {}).get(issue.rule, issue.severity)) for issue in issues]
