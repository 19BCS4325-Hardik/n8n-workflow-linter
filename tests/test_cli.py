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
