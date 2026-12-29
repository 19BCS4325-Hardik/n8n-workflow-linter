from __future__ import annotations

from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow


def pinned_data(workflow: Workflow) -> Iterator[Issue]:
    """Pinned data is often copied from a real run, so sharing the export shares it too."""
    # Disabled nodes count as well: their data is still in the file.
    for name in workflow.pinned:
        yield Issue("pinned-data", "warning", "has pinned test data, which is shared with the export", name)
