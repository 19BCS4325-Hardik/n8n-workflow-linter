from pathlib import Path

from n8n_linter.cli import main

FIXTURES = Path(__file__).parent / "fixtures"


def test_reports_problems_and_exits_with_1(capsys):
    assert main([str(FIXTURES / "problems.json")]) == 1
    output = capsys.readouterr().out
    assert '"Send to CRM" has a hardcoded value in "X-Api-Key" [hardcoded-secret]' in output
    assert '"Old filter" is not connected to anything [disconnected-node]' in output


def test_clean_workflow_exits_with_0(tmp_path, capsys):
    path = tmp_path / "clean.json"
    path.write_text('{"nodes": [], "connections": {}}')
    assert main([str(path)]) == 0
    assert "no problems found" in capsys.readouterr().out


def test_missing_file_exits_with_2(tmp_path):
    assert main([str(tmp_path / "missing.json")]) == 2


def write(path, text='{"nodes": [], "connections": {}}'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_folder_is_searched_for_workflows(tmp_path, capsys):
    for name in ("b.json", "a.JSON", "team/c.json", "notes.txt", ".hidden.json", ".git/d.json", "node_modules/e.json"):
        write(tmp_path / name)
    write(tmp_path / "package.json", '{"name": "not a workflow"}')
    write(tmp_path / "list.json", "[1, 2]")
    assert main([str(tmp_path)]) == 0
    output = capsys.readouterr()
    expected = [tmp_path / "a.JSON", tmp_path / "b.json", tmp_path / "team" / "c.json"]
    assert output.out.splitlines() == [f"{path}: no problems found" for path in expected]
    assert output.err == ""


def test_folder_exit_code_is_the_worst_of_its_files(tmp_path, capsys):
    write(tmp_path / "clean.json")
    write(tmp_path / "problems.json", (FIXTURES / "problems.json").read_text())
    assert main([str(tmp_path)]) == 1
    write(tmp_path / "broken.json", "{")
    assert main([str(tmp_path)]) == 2
    assert "broken.json: not valid JSON" in capsys.readouterr().err


def test_folder_without_workflows_exits_with_2(tmp_path, capsys):
    write(tmp_path / "package.json", "{}")
    assert main([str(tmp_path)]) == 2
    assert "no workflow files found" in capsys.readouterr().err


def test_other_json_is_an_error_when_named_directly(tmp_path, capsys):
    write(tmp_path / "package.json", "{}")
    assert main([str(tmp_path / "package.json")]) == 2
    assert 'expected a JSON object with a "nodes" list' in capsys.readouterr().err
