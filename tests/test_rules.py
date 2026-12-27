import pytest

from n8n_linter.rules.disconnected import disconnected_node
from n8n_linter.rules.secrets import hardcoded_secret
from n8n_linter.workflow import Workflow


def workflow(*nodes, connections=None):
    return Workflow.from_dict({"nodes": list(nodes), "connections": connections or {}})


def node(name, **extra):
    return {"name": name, "type": "n8n-nodes-base.set", **extra}


def test_disconnected_node_is_reported():
    links = {"A": {"main": [[{"node": "B"}]]}}
    issues = list(disconnected_node(workflow(node("A"), node("B"), node("C"), connections=links)))
    assert [i.node for i in issues] == ["C"]


def test_single_and_disabled_nodes_are_not_disconnected():
    assert not list(disconnected_node(workflow(node("A"))))
    links = {"A": {"main": [[{"node": "B"}]]}}
    assert not list(disconnected_node(workflow(node("A"), node("B"), node("C", disabled=True), connections=links)))


@pytest.mark.parametrize(
    "parameters",
    [
        {"password": "hunter2"},
        {"options": {"apiKey": "abc"}},
        {"headers": [{"name": "Authorization", "value": "Bearer abc"}]},
    ],
)
def test_hardcoded_secret_is_reported_without_its_value(parameters):
    (issue,) = hardcoded_secret(workflow(node("A", parameters=parameters)))
    assert issue.severity == "error"
    assert "hunter2" not in issue.message and "abc" not in issue.message


@pytest.mark.parametrize(
    "parameters",
    [{"password": ""}, {"apiKey": "={{ $env.API_KEY }}"}, {"name": "Accept", "value": "application/json"}],
)
def test_safe_values_are_not_reported(parameters):
    assert not list(hardcoded_secret(workflow(node("A", parameters=parameters))))
