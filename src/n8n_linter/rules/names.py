from __future__ import annotations

import re
from collections.abc import Iterator

from n8n_linter.issue import Issue
from n8n_linter.workflow import Node, Workflow

# n8n adds a number without a space when a name is already taken: "HTTP Request1".
# With a space it can be part of a real name, like "Magento 2".
NUMBERED = re.compile(r"(.*[^\s\d])\d+")
# Most default names match the node's type: "httpRequest" is named "HTTP Request".
# These are common nodes where they differ.
OTHER_DEFAULTS = {
    "n8n-nodes-base.code": {"Code in JavaScript", "Code in Python"},
    "n8n-nodes-base.emailSend": {"Send Email"},
    "n8n-nodes-base.noOp": {"No Operation, do nothing"},
    "n8n-nodes-base.readWriteFile": {"Read/Write Files from Disk"},
    "n8n-nodes-base.set": {"Edit Fields"},
    "n8n-nodes-base.splitInBatches": {"Loop Over Items"},
    "@n8n/n8n-nodes-langchain.agent": {"AI Agent"},
    "@n8n/n8n-nodes-langchain.chainLlm": {"Basic LLM Chain"},
    "@n8n/n8n-nodes-langchain.lmChatGoogleGemini": {"Google Gemini Chat Model"},
    "@n8n/n8n-nodes-langchain.lmChatOpenAi": {"OpenAI Chat Model"},
    "@n8n/n8n-nodes-langchain.memoryBufferWindow": {"Simple Memory"},
    "@n8n/n8n-nodes-langchain.outputParserStructured": {"Structured Output Parser"},
}


def default_node_name(workflow: Workflow) -> Iterator[Issue]:
    """A name like "HTTP Request1" doesn't say what the node does, in the editor or in expressions."""
    for node in workflow.nodes:
        if not node.is_note and not node.disabled and _is_numbered_default(node):
            yield Issue("default-node-name", "warning", "has a default name that doesn't say what it does", node.name)


def _is_numbered_default(node: Node) -> bool:
    match = NUMBERED.fullmatch(node.name)
    if not match:
        return False
    short_type = node.type.rsplit(".", 1)[-1]
    defaults = {short_type, *OTHER_DEFAULTS.get(node.type, ())}
    return _simplify(match[1]) in {_simplify(name) for name in defaults}


def _simplify(name: str) -> str:
    return re.sub(r"[\W_]", "", name).lower()
