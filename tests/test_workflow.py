import pytest

from n8n_linter.workflow import Connection, Workflow, WorkflowError, load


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
