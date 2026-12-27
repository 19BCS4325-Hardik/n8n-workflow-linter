"""Every rule is a function that takes a Workflow and yields Issues."""

from __future__ import annotations

from n8n_linter.issue import Issue
from n8n_linter.rules.disconnected import disconnected_node
from n8n_linter.rules.secrets import hardcoded_secret
from n8n_linter.workflow import Workflow

RULES = (disconnected_node, hardcoded_secret)


def run_rules(workflow: Workflow) -> list[Issue]:
    return [issue for rule in RULES for issue in rule(workflow)]
