import pytest

from n8n_linter.rules.disconnected import disconnected_node
from n8n_linter.rules.duplicates import duplicate_node_name
from n8n_linter.rules.secrets import hardcoded_secret
from n8n_linter.rules.targets import missing_target
from n8n_linter.rules.triggers import no_trigger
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


def test_duplicate_node_name_is_reported_once_per_name():
    (issue,) = duplicate_node_name(workflow(node("A"), node("B"), node("A"), node("A")))
    assert (issue.node, issue.severity) == ("A", "error")
    assert issue.message == "is the name of 3 nodes"


def test_node_names_that_differ_in_case_are_not_duplicates():
    assert not list(duplicate_node_name(workflow(node("Merge"), node("merge"))))


def test_missing_target_is_reported_once_per_pair():
    links = {"A": {"main": [[{"node": "B"}, {"node": "Gone"}], [{"node": "Gone"}]]}}
    (issue,) = missing_target(workflow(node("A"), node("B"), connections=links))
    assert (issue.node, issue.severity) == ("A", "error")
    assert issue.message == 'connects to "Gone", which doesn\'t exist'


def test_missing_target_covers_ai_connections():
    links = {"Model": {"ai_languageModel": [[{"node": "Old agent"}]]}}
    assert [i.node for i in missing_target(workflow(node("Model"), connections=links))] == ["Model"]


def test_existing_targets_are_not_reported():
    links = {"A": {"main": [[{"node": "B"}]]}}
    assert not list(missing_target(workflow(node("A"), node("B"), connections=links)))


def test_workflow_without_trigger_is_reported_once():
    (issue,) = no_trigger(workflow(node("A"), node("B")))
    assert (issue.rule, issue.severity, issue.node) == ("no-trigger", "warning", None)


def test_disabled_trigger_does_not_count():
    trigger = node("Every day", type="n8n-nodes-base.scheduleTrigger", disabled=True)
    assert len(list(no_trigger(workflow(trigger, node("A"))))) == 1


@pytest.mark.parametrize(
    "trigger_type",
    [
        "n8n-nodes-base.scheduleTrigger",
        "n8n-nodes-base.webhook",
        "n8n-nodes-base.emailReadImap",
        "@n8n/n8n-nodes-langchain.chatTrigger",
    ],
)
def test_workflow_with_trigger_is_not_reported(trigger_type):
    assert not list(no_trigger(workflow(node("Start", type=trigger_type), node("A"))))


def test_workflow_with_only_notes_needs_no_trigger():
    assert not list(no_trigger(workflow(node("Note", type="n8n-nodes-base.stickyNote"))))
