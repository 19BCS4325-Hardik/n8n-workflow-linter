import pytest

from n8n_linter.rules import RULES, run_rules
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


def workflow(*nodes, connections=None, settings=None):
    return Workflow.from_dict({"nodes": list(nodes), "connections": connections or {}, "settings": settings})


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


WEBHOOK = node("Webhook", type="n8n-nodes-base.webhook")


@pytest.mark.parametrize("settings", [None, {"executionOrder": "v1"}, {"errorWorkflow": "DEFAULT"}])
def test_missing_error_workflow_is_reported(settings):
    (issue,) = no_error_workflow(workflow(WEBHOOK, settings=settings))
    assert (issue.rule, issue.severity, issue.node) == ("no-error-workflow", "warning", None)


def test_chosen_error_workflow_is_not_reported():
    assert not list(no_error_workflow(workflow(WEBHOOK, settings={"errorWorkflow": "abc123"})))


def test_error_trigger_makes_a_workflow_its_own_error_workflow():
    error_trigger = node("On error", type="n8n-nodes-base.errorTrigger")
    assert not list(no_error_workflow(workflow(WEBHOOK, error_trigger)))


def test_manual_workflow_needs_no_error_workflow():
    manual = node("Run", type="n8n-nodes-base.manualTrigger")
    assert not list(no_error_workflow(workflow(manual)))
    assert len(list(no_error_workflow(workflow(manual, WEBHOOK)))) == 1


def http_request(**extra):
    return node("Call API", **{"type": "n8n-nodes-base.httpRequest", **extra})


@pytest.mark.parametrize("parameters", [{}, {"method": "PUT"}, {"requestMethod": "DELETE"}])
def test_http_request_without_retry_is_reported(parameters):
    (issue,) = http_no_retry(workflow(http_request(parameters=parameters)))
    assert (issue.rule, issue.severity, issue.node) == ("http-no-retry", "warning", "Call API")


@pytest.mark.parametrize(
    "parameters", [{"method": "POST"}, {"requestMethod": "PATCH"}, {"method": "={{ $json.method }}"}]
)
def test_requests_that_may_not_be_safe_to_repeat_are_not_reported(parameters):
    assert not list(http_no_retry(workflow(http_request(parameters=parameters))))


@pytest.mark.parametrize("request_node", [http_request(retryOnFail=True), http_request(disabled=True), node("Set")])
def test_retrying_disabled_and_other_nodes_are_not_reported(request_node):
    assert not list(http_no_retry(workflow(request_node)))


@pytest.mark.parametrize(
    "parameters",
    [
        {"url": "http://api.example.com/leads?token=abc"},
        {"url": "=http://api.example.com/leads/{{ $json['id'] }}"},
        {"url": "HTTP://user:abc@API.example.com:8080"},
        {"assignments": [{"name": "baseUrl", "value": "http://api.example.com"}]},
    ],
)
def test_insecure_url_is_reported_with_only_its_host(parameters):
    (issue,) = insecure_url(workflow(node("A", parameters=parameters)))
    assert (issue.rule, issue.severity, issue.node) == ("insecure-url", "warning", "A")
    assert issue.message == 'uses http instead of https for "api.example.com"'


def test_insecure_url_is_reported_once_per_host():
    parameters = {"a": "http://one.example.com/x", "b": "http://one.example.com/y", "c": "http://8.8.8.8"}
    assert len(list(insecure_url(workflow(node("A", parameters=parameters))))) == 2


@pytest.mark.parametrize(
    "url",
    [
        "https://api.example.com",
        "http://localhost:5678",
        "http://127.0.0.1",
        "http://[::1]:3000/x",
        "http://192.168.1.20/api",
        "http://ollama:11434",
        "http://host.docker.internal:8000",
        "=http://{{ $json['host'] }}/api",
        "http://[broken",
        "See http://example.com for details",
    ],
)
def test_secure_local_and_unknown_addresses_are_not_reported(url):
    assert not list(insecure_url(workflow(node("A", parameters={"url": url}))))


def test_proxies_notes_and_disabled_nodes_may_use_http():
    parameters = {"url": "http://example.com"}
    note = node("Note", type="n8n-nodes-base.stickyNote", parameters={"content": "http://example.com"})
    proxy = node("A", parameters={"options": {"proxy": "http://proxy.example.com:3128"}})
    assert not list(insecure_url(workflow(note, proxy, node("B", disabled=True, parameters=parameters))))


def webhook(parameters, **extra):
    return node("Webhook", type="n8n-nodes-base.webhook", parameters=parameters, **extra)


@pytest.mark.parametrize(
    "parameters", [{"path": "leads"}, {"authentication": "none"}, {"options": {"ipWhitelist": ""}}]
)
def test_open_webhook_is_reported(parameters):
    (issue,) = webhook_no_auth(workflow(webhook(parameters)))
    assert (issue.rule, issue.severity, issue.node) == ("webhook-no-auth", "warning", "Webhook")


@pytest.mark.parametrize(
    "parameters",
    [{"authentication": "headerAuth"}, {"authentication": "jwtAuth"}, {"options": {"ipWhitelist": "192.0.2.10"}}],
)
def test_protected_webhook_is_not_reported(parameters):
    assert not list(webhook_no_auth(workflow(webhook(parameters))))


def test_disabled_webhooks_and_other_nodes_are_not_reported():
    assert not list(webhook_no_auth(workflow(webhook({}, disabled=True), node("Set"))))


def test_disabled_node_is_reported():
    (issue,) = disabled_node(workflow(node("A"), node("B", disabled=True)))
    assert (issue.rule, issue.severity, issue.node) == ("disabled-node", "warning", "B")


def test_enabled_nodes_and_notes_are_not_reported_as_disabled():
    note = node("Note", type="n8n-nodes-base.stickyNote", disabled=True)
    assert not list(disabled_node(workflow(node("A"), node("B", disabled=False), note)))


def test_disabled_node_is_not_reported_by_other_rules_too():
    unused = webhook({"url": "http://example.com"}, disabled=True)
    issues = run_rules(workflow(node("Run", type="n8n-nodes-base.manualTrigger"), unused))
    assert [i.rule for i in issues if i.node == "Webhook"] == ["disabled-node"]


@pytest.mark.parametrize(
    ("name", "node_type"),
    [
        ("HTTP Request1", "n8n-nodes-base.httpRequest"),
        ("Google Sheets12", "n8n-nodes-base.googleSheets"),
        ("Set2", "n8n-nodes-base.set"),
        ("Edit Fields2", "n8n-nodes-base.set"),
        ("OpenAI Chat Model1", "@n8n/n8n-nodes-langchain.lmChatOpenAi"),
    ],
)
def test_numbered_default_name_is_reported(name, node_type):
    (issue,) = default_node_name(workflow(node(name, type=node_type)))
    assert (issue.rule, issue.severity, issue.node) == ("default-node-name", "warning", name)


@pytest.mark.parametrize(
    ("name", "node_type"),
    [
        ("HTTP Request", "n8n-nodes-base.httpRequest"),
        ("Get leads1", "n8n-nodes-base.httpRequest"),
        ("Edit Fields1", "n8n-nodes-base.httpRequest"),
        ("Magento 2", "n8n-nodes-base.magento2"),
        ("S3", "n8n-nodes-base.s3"),
        ("2", "n8n-nodes-base.set"),
    ],
)
def test_other_names_are_not_reported(name, node_type):
    assert not list(default_node_name(workflow(node(name, type=node_type))))


def test_disabled_nodes_and_notes_may_have_default_names():
    note = node("Sticky Note1", type="n8n-nodes-base.stickyNote")
    assert not list(default_node_name(workflow(note, node("Set1", disabled=True))))


def links(*pairs, kind="main"):
    return {source: {kind: [[{"node": target}]]} for source, target in pairs}


def test_nodes_that_no_trigger_leads_to_are_reported():
    connections = links(("Webhook", "A"), ("B", "C"))
    issues = list(unreachable_node(workflow(WEBHOOK, node("A"), node("B"), node("C"), connections=connections)))
    assert [(i.rule, i.severity, i.node) for i in issues] == [
        ("unreachable-node", "warning", "B"),
        ("unreachable-node", "warning", "C"),
    ]


def test_loops_are_followed_once():
    connections = links(("Webhook", "A"), ("A", "B"), ("B", "A"), ("C", "D"), ("D", "C"))
    nodes = [WEBHOOK, *map(node, "ABCD")]
    assert [i.node for i in unreachable_node(workflow(*nodes, connections=connections))] == ["C", "D"]


def test_ai_nodes_are_reached_through_their_agent():
    connections = {
        **links(("Webhook", "Agent")),
        **links(("Model", "Agent"), ("Search", "Agent"), ("Embeddings", "Search"), kind="ai_tool"),
        **links(("Old model", "Old agent"), kind="ai_languageModel"),
    }
    names = ("Agent", "Model", "Search", "Embeddings", "Old model", "Old agent")
    issues = unreachable_node(workflow(WEBHOOK, *map(node, names), connections=connections))
    assert [i.node for i in issues] == ["Old model", "Old agent"]


def test_disabled_nodes_pass_data_on_but_disabled_triggers_start_nothing():
    old_trigger = node("Every day", type="n8n-nodes-base.scheduleTrigger", disabled=True)
    connections = links(("Webhook", "A"), ("A", "B"), ("Every day", "C"))
    nodes = [WEBHOOK, old_trigger, node("A", disabled=True), node("B"), node("C")]
    assert [i.node for i in unreachable_node(workflow(*nodes, connections=connections))] == ["C"]


def test_disconnected_nodes_and_missing_triggers_are_left_to_other_rules():
    assert not list(unreachable_node(workflow(WEBHOOK, node("A"))))
    assert not list(unreachable_node(workflow(node("A"), node("B"), connections=links(("A", "B")))))


@pytest.mark.parametrize(
    "parameters",
    [
        {"url": "=https://example.com/{{ $('Gone').item.json.id }}"},
        {"text": '={{ $node["Gone"].json.id }}'},
        {"text": "={{ $node.Gone.json.id }}"},
        {"text": "={{ $items('Gone', 0, 0)[0].json.id }}"},
        {"text": "={{ $item(0).$node['Gone'].json.id }}"},
        {"assignments": [{"value": "={{ $( `Gone` ).first().json.a }} {{ $('Gone').first().json.b }}"}]},
        {"jsCode": "const url = 'https://example.com';\nreturn $('Gone').all();"},
        {"functionCode": "return $items('Gone');"},
    ],
)
def test_reference_to_missing_node_is_reported_once(parameters):
    (issue,) = unknown_node_reference(workflow(node("A", parameters=parameters), node("B")))
    assert (issue.rule, issue.severity, issue.node) == ("unknown-node-reference", "error", "A")
    assert issue.message == 'uses data from "Gone", which doesn\'t exist'


@pytest.mark.parametrize(
    "parameters",
    [
        {"text": "={{ $('Bob\\'s list').item.json.id }}"},
        {"text": '={{ $("Bob\'s list").item.json.id }}'},
        {"text": "={{ $('Get ' + $json.name).item.json.id }}"},
        {"text": "={{ $(`Get ${$json.name}`).item.json.id }}"},
        {"text": "{{ $('Gone').item.json.id }}"},
        {"html": "=<script>$('h1').hide()</script>{{ $json.id }}"},
        {"jsCode": "// was $('Gone')\n/* or $('Gone') */\nreturn $input.all();"},
        {"jsCode": "const $ = cheerio.load($json.html);\nreturn [{ json: { title: $('h1').text() } }];"},
    ],
)
def test_existing_unknowable_and_inactive_references_are_not_reported(parameters):
    assert not list(unknown_node_reference(workflow(node("A", parameters=parameters), node("Bob's list"))))


def test_disabled_nodes_and_notes_may_refer_to_missing_nodes():
    parameters = {"content": "={{ $('Gone').item.json.id }}"}
    note = node("Note", type="n8n-nodes-base.stickyNote", parameters=parameters)
    assert not list(unknown_node_reference(workflow(note, node("A", disabled=True, parameters=parameters))))


def test_pinned_data_is_reported_for_each_node_even_if_disabled():
    pinned = {"A": [{"json": {"email": "ana@example.com"}}], "B": [{"json": {}}], "C": []}
    data = {"nodes": [node("A"), node("B", disabled=True), node("C"), node("D")], "pinData": pinned}
    issues = list(pinned_data(Workflow.from_dict(data)))
    assert [(i.rule, i.severity, i.node) for i in issues] == [
        ("pinned-data", "warning", "A"),
        ("pinned-data", "warning", "B"),
    ]
    assert not any("ana@example.com" in i.message for i in issues)


@pytest.mark.parametrize("extra", [{}, {"pinData": {}}, {"pinData": None}])
def test_no_pinned_data(extra):
    assert not list(pinned_data(Workflow.from_dict({"nodes": [node("A")], **extra})))


def test_every_rule_reports_under_its_own_name():
    fetch = {"type": "n8n-nodes-base.httpRequest", "parameters": {"url": "http://example.com", "password": "not-real"}}
    problems = Workflow.from_dict(
        {
            "nodes": [
                node("Hook", type="n8n-nodes-base.webhook"),
                node("HTTP Request1", **fetch),
                node("Twin", parameters={"value": "={{ $('Gone').item.json.id }}"}),
                node("Twin"),
                node("Alone"),
                node("Off", disabled=True),
            ],
            "connections": {"HTTP Request1": {"main": [[{"node": "Twin"}, {"node": "Missing"}]]}},
            "pinData": {"Hook": [{"json": {}}]},
        }
    )
    no_trigger_problems = workflow(node("A"))
    for name in RULES:
        issues = run_rules(problems, [name]) + run_rules(no_trigger_problems, [name])
        assert {i.rule for i in issues} == {name}
