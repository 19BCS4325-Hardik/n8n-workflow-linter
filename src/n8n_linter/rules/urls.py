from __future__ import annotations

from collections.abc import Iterator
from ipaddress import ip_address
from typing import Any
from urllib.parse import urlsplit

from n8n_linter.issue import Issue
from n8n_linter.workflow import Workflow

LOCAL_SUFFIXES = (".localhost", ".local", ".internal", ".lan", ".home.arpa")


def insecure_url(workflow: Workflow) -> Iterator[Issue]:
    """Anyone on the way can read or change what is sent over plain http."""
    for node in workflow.nodes:
        if node.is_note or node.disabled:
            continue
        hosts = (_http_host(text) for text in _texts(node.parameters))
        # Only the host is shown: the rest of the address can hold a token.
        for host in dict.fromkeys(h for h in hosts if h and not _is_local(h)):
            yield Issue("insecure-url", "warning", f'uses http instead of https for "{host}"', node.name)


def _texts(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, child in value.items():
            if key != "proxy":  # https requests also go through http:// proxies, still encrypted
                yield from _texts(child)
    elif isinstance(value, list):
        for child in value:
            yield from _texts(child)


def _http_host(text: str) -> str | None:
    """The host if the whole text is an http:// address, not if it only mentions one."""
    address = text.removeprefix("=").strip()  # n8n puts "=" in front of expressions
    if not address.lower().startswith("http://"):
        return None
    try:
        parts = urlsplit(address)
        host = parts.hostname
    except ValueError:
        return None
    # A host with an expression or a space in it isn't known, or isn't a host.
    return None if "{{" in parts.netloc or " " in parts.netloc else host


def _is_local(host: str) -> bool:
    try:
        address = ip_address(host)
    except ValueError:
        # Names without a dot, like "ollama", are other containers or machines on the same network.
        return "." not in host or host.endswith(LOCAL_SUFFIXES)
    return address.is_private or address.is_loopback or address.is_link_local
