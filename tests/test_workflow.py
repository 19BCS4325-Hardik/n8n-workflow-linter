import pytest

from n8n_linter.workflow import Connection, NotAWorkflow, Workflow, WorkflowError, load


def test_reads_connections_and_skips_unused_outputs():
    workflow = Workflow.from_dict(
        {
            "nodes": [{"name": "If", "type": "n8n-nodes-base.if"}, {"name": "Slack", "type": "n8n-nodes-base.slack"}],
            "connections": {"If": {"main": [None, [{"node": "Slack", "type": "main", "index": 0}]]}},
        }
    )
    assert workflow.connections == (Connection("If", "Slack"),)


@pytest.mark.parametrize("data", [[], {}, {"nodes": [{"name": "No type"}]}, {"nodes": [], "connections": "x"}, {"nodes": [], "pinData": "x"}])
def test_rejects_other_json(data):
    with pytest.raises(WorkflowError):
        Workflow.from_dict(data)


def test_rejects_broken_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{")
    with pytest.raises(WorkflowError):
        load(path)


def test_loads_a_single_workflow_and_a_list(tmp_path):
    path = tmp_path / "export.json"
    path.write_text('{"name": "A", "nodes": []}')
    assert [w.name for w in load(path)] == ["A"]
    path.write_text('[{"name": "A", "nodes": []}, {"name": "B", "nodes": []}]')
    assert [w.name for w in load(path)] == ["A", "B"]


@pytest.mark.parametrize("text", ["[]", "[1, 2]", '[{"name": "x"}]'])
def test_list_without_workflows_is_not_a_workflow(tmp_path, text):
    path = tmp_path / "list.json"
    path.write_text(text)
    with pytest.raises(NotAWorkflow):
        load(path)


@pytest.mark.parametrize("second", ["1", '{"nodes": [{"name": "No type"}]}', '{"nodes": [], "connections": {"A": []}}'])
def test_error_says_which_workflow_in_the_list_is_broken(tmp_path, second):
    path = tmp_path / "list.json"
    path.write_text(f'[{{"nodes": []}}, {second}]')
    with pytest.raises(WorkflowError, match="workflow 2 in the list") as caught:
        load(path)
    assert not isinstance(caught.value, NotAWorkflow)  # a folder search must not skip it
