"""Loads exported n8n workflows and answers questions about their graphs."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

STICKY_NOTE = "n8n-nodes-base.stickyNote"
# Trigger types normally end in "Trigger". These are the exceptions, some only in older exports.
OTHER_TRIGGERS = {
    "n8n-nodes-base.webhook",
    "n8n-nodes-base.emailReadImap",
    "n8n-nodes-base.cron",
    "n8n-nodes-base.interval",
    "n8n-nodes-base.start",
}


class WorkflowError(ValueError):
    """The file is not a readable n8n workflow export."""


class NotAWorkflow(WorkflowError):
    """The file is valid JSON, but something other than a workflow."""


@dataclass(frozen=True)
class Node:
    name: str
    type: str
    parameters: dict[str, Any] = field(default_factory=dict)
    disabled: bool = False
    retry_on_fail: bool = False

    @property
    def is_note(self) -> bool:
        return self.type == STICKY_NOTE

    @property
    def is_trigger(self) -> bool:
        return self.type.endswith("Trigger") or self.type in OTHER_TRIGGERS


@dataclass(frozen=True)
class Connection:
    source: str
    target: str
    kind: str = "main"


@dataclass(frozen=True)
class Workflow:
    name: str
    nodes: tuple[Node, ...]
    connections: tuple[Connection, ...]
    settings: dict[str, Any] = field(default_factory=dict)
    pinned: tuple[str, ...] = ()  # names of the nodes with pinned data

    @classmethod
    def from_dict(cls, data: Any) -> Workflow:
        if not isinstance(data, dict) or not isinstance(data.get("nodes"), list):
            raise NotAWorkflow('expected a JSON object with a "nodes" list')
        nodes = []
        for raw in data["nodes"]:
            if not isinstance(raw, dict) or "name" not in raw or "type" not in raw:
                raise WorkflowError('every node needs a "name" and a "type"')
            nodes.append(
                Node(
                    name=raw["name"],
                    type=raw["type"],
                    parameters=raw.get("parameters") or {},
                    disabled=bool(raw.get("disabled")),
                    retry_on_fail=bool(raw.get("retryOnFail")),
                )
            )
        return cls(
            name=data.get("name") or "Unnamed workflow",
            nodes=tuple(nodes),
            connections=tuple(_read_connections(data.get("connections") or {})),
            settings=data.get("settings") or {},
            pinned=tuple(_read_pinned(data.get("pinData") or {})),
        )


def _read_connections(raw: Any):
    """n8n stores connections as {source: {kind: [[{"node": target}, ...], ...]}}."""
    if not isinstance(raw, dict):
        raise WorkflowError('"connections" must be an object')
    for source, kinds in raw.items():
        for kind, outputs in kinds.items():
            for output in outputs:
                for link in output or []:  # an unused output is exported as null
                    yield Connection(source, link["node"], kind)


def _read_pinned(raw: Any):
    """n8n stores pinned data as {node: [{"json": {...}}, ...]}."""
    if not isinstance(raw, dict):
        raise WorkflowError('"pinData" must be an object')
    return (name for name, items in raw.items() if items)


def load(path: Path) -> list[Workflow]:
    """Reads one workflow, or the list that `n8n export:workflow` writes."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise WorkflowError(f"not valid JSON: {error}") from error
    return _read_list(data) if isinstance(data, list) else [_read_workflow(data)]


def _read_list(items: list[Any]) -> list[Workflow]:
    if not any(isinstance(item, dict) and isinstance(item.get("nodes"), list) for item in items):
        raise NotAWorkflow("the list has no workflows in it")
    workflows = []
    for number, item in enumerate(items, start=1):
        try:
            workflows.append(_read_workflow(item))
        except WorkflowError as error:
            raise WorkflowError(f"workflow {number} in the list: {error}") from error
    return workflows


def _read_workflow(data: Any) -> Workflow:
    try:
        return Workflow.from_dict(data)
    except (AttributeError, KeyError, TypeError) as error:
        raise WorkflowError(f"unexpected structure: {error}") from error
