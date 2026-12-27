from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow

MANUAL_TRIGGER = "n8n-nodes-base.manualTrigger"
ERROR_TRIGGER = "n8n-nodes-base.errorTrigger"


def no_error_workflow(workflow: Workflow) -> Iterator[Issue]:
    """Without an error workflow, a run that fails in the background goes unnoticed."""
    triggers = {n.type for n in workflow.nodes if n.is_trigger and not n.disabled}
    # n8n doesn't call error workflows for manual runs, and a workflow
    # with an Error Trigger is its own error workflow.
    if not triggers - {MANUAL_TRIGGER} or ERROR_TRIGGER in triggers:
        return
    # "DEFAULT" is how n8n stores "no workflow chosen".
    if workflow.settings.get("errorWorkflow") in (None, "", "DEFAULT"):
        yield Issue("no-error-workflow", "warning", "no error workflow is set, so failed runs can go unnoticed")
