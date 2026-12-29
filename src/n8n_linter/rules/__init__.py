"""Every rule is a function that takes a Workflow and yields Issues."""

from __future__ import annotations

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

RULES = (
    disconnected_node,
    hardcoded_secret,
    duplicate_node_name,
    missing_target,
    no_trigger,
    no_error_workflow,
    http_no_retry,
    insecure_url,
    webhook_no_auth,
    disabled_node,
    default_node_name,
    unreachable_node,
    unknown_node_reference,
    pinned_data,
)


def run_rules(workflow: Workflow) -> list[Issue]:
    return [issue for rule in RULES for issue in rule(workflow)]
