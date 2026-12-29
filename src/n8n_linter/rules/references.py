from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow

EXPRESSION = re.compile(r"\{\{(.*?)\}\}", re.S)
# Fields that hold plain JavaScript: the Code node and the older Function nodes.
CODE_FIELDS = {"jsCode", "functionCode"}
QUOTED = r"""(?P<quote>['"`])(?P<name>(?:\\.|(?!(?P=quote)).)+)(?P=quote)"""
# $('Name'), $items('Name') and $node['Name']. A name built from parts, like $('A' + x), doesn't match.
QUOTED_REFERENCE = re.compile(rf"(?:(?<![\w$.])\$\(|(?<![\w$])\$items\(|(?<![\w$])\$node\[)\s*{QUOTED}\s*[\]),]")
DOT_REFERENCE = re.compile(r"(?<![\w$])\$node\.(?P<name>[\w$]+)")
# The colon keeps the "//" of web addresses.
COMMENT = re.compile(r"/\*.*?\*/|(?<!:)//[^\n]*", re.S)
# Code that parses web pages often sets its own $, so $('h1') isn't a node there.
OWN_DOLLAR = re.compile(r"\b(?:const|let|var)\s+\$(?![\w$])")


def unknown_node_reference(workflow: Workflow) -> Iterator[Issue]:
    """n8n stops with an error when an expression uses a node that doesn't exist."""
    names = {n.name for n in workflow.nodes}
    for node in workflow.nodes:
        if node.is_note or node.disabled:
            continue
        used = (name for script in _scripts(node.parameters) for name in _references(script))
        for name in dict.fromkeys(used):
            if name not in names:
                message = f'uses data from "{name}", which doesn\'t exist'
                yield Issue("unknown-node-reference", "error", message, node.name)


def _scripts(value: Any, field: str = "") -> Iterator[str]:
    """Every piece of JavaScript in the parameters. Other text is never run, whatever it looks like."""
    if isinstance(value, str):
        if value.startswith("="):  # n8n puts "=" in front of expressions
            yield from EXPRESSION.findall(value)
        elif field in CODE_FIELDS:
            yield COMMENT.sub("", value)
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from _scripts(child, key)
    elif isinstance(value, list):
        for child in value:
            yield from _scripts(child)


def _references(script: str) -> Iterator[str]:
    if OWN_DOLLAR.search(script):
        return
    for match in QUOTED_REFERENCE.finditer(script):
        if match["quote"] != "`" or "${" not in match["name"]:
            yield re.sub(r"\\(.)", r"\1", match["name"])
    for match in DOT_REFERENCE.finditer(script):
        yield match["name"]
