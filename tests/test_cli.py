import json
from pathlib import Path

import pytest

from n8n_linter.cli import main
from n8n_linter.rules import DESCRIPTIONS, RULES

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
    assert output.out.splitlines() == [
        *(f"{path}: no problems found" for path in expected),
        "0 errors, 0 warnings in 3 workflows",
    ]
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


def test_every_workflow_in_a_list_is_checked(tmp_path, capsys):
    problems = (FIXTURES / "problems.json").read_text()
    path = tmp_path / "all.json"
    write(path, f'[{{"name": "Clean", "nodes": []}}, {problems}]')
    assert main([str(path)]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == f"{path} (Clean): no problems found"
    assert len(lines) > 2 and all(line.startswith(f"{path} (Lead sync): ") for line in lines[1:-1])
    assert lines[-1].endswith(" in 2 workflows")


def test_list_with_one_workflow_looks_like_a_single_file(tmp_path, capsys):
    path = tmp_path / "one.json"
    write(path, '[{"name": "Clean", "nodes": []}]')
    assert main([str(path)]) == 0
    assert capsys.readouterr().out == f"{path}: no problems found\n0 errors, 0 warnings in 1 workflow\n"


def test_summary_counts_errors_and_warnings(capsys):
    path = str(FIXTURES / "problems.json")
    main([path])
    assert capsys.readouterr().out.splitlines()[-1] == "1 error, 4 warnings in 1 workflow"
    main(["--ignore", "hardcoded-secret", path, path])
    assert capsys.readouterr().out.splitlines()[-1] == "0 errors, 8 warnings in 2 workflows"


def test_no_summary_when_nothing_could_be_checked(tmp_path, capsys):
    write(tmp_path / "broken.json", "{")
    assert main([str(tmp_path)]) == 2
    assert capsys.readouterr().out == ""


def test_json_format_lists_every_problem(capsys):
    path = str(FIXTURES / "problems.json")
    assert main(["--format", "json", path]) == 1
    problems = json.loads(capsys.readouterr().out)
    assert {
        "file": path,
        "workflow": "Lead sync",
        "node": "Old filter",
        "rule": "disconnected-node",
        "severity": "warning",
        "message": "is not connected to anything",
    } in problems
    assert [p["node"] for p in problems if p["rule"] == "no-error-workflow"] == [None]


def test_json_format_is_valid_without_problems_or_with_broken_files(tmp_path, capsys):
    write(tmp_path / "clean.json")
    assert main(["--format", "json", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out) == []
    write(tmp_path / "broken.json", "{")
    assert main(["--format", "json", str(tmp_path)]) == 2
    output = capsys.readouterr()
    assert json.loads(output.out) == []
    assert "broken.json: not valid JSON" in output.err


def test_github_format_prints_annotations(capsys):
    path = FIXTURES / "problems.json"
    assert main(["--format", "github", str(path)]) == 1
    lines = capsys.readouterr().out.splitlines()
    file = path.as_posix()
    assert f'::warning file={file},title=disconnected-node::"Old filter" is not connected to anything' in lines
    assert any(line.startswith(f"::error file={file},title=hardcoded-secret::") for line in lines)
    assert lines[-1] == "1 error, 4 warnings in 1 workflow"


def test_github_format_without_problems_or_with_broken_files(tmp_path, capsys):
    write(tmp_path / "clean.json")
    assert main(["--format", "github", str(tmp_path / "clean.json")]) == 0
    assert capsys.readouterr().out == "0 errors, 0 warnings in 1 workflow\n"
    write(tmp_path / "broken.json", "{")
    assert main(["--format", "github", str(tmp_path / "broken.json")]) == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert "broken.json: not valid JSON" in output.err


def test_unknown_format_is_rejected(capsys):
    with pytest.raises(SystemExit) as caught:
        main(["--format", "xml", "a.json"])
    assert caught.value.code == 2
    assert "invalid choice" in capsys.readouterr().err


def rules_found(capsys, *args):
    main(["--format", "json", *args, str(FIXTURES / "problems.json")])
    return {problem["rule"] for problem in json.loads(capsys.readouterr().out)}


def test_select_and_ignore_choose_the_rules(capsys):
    everything = rules_found(capsys)
    assert {"disconnected-node", "hardcoded-secret", "http-no-retry"} <= everything
    assert rules_found(capsys, "--select", "disconnected-node, http-no-retry") == {"disconnected-node", "http-no-retry"}
    assert rules_found(capsys, "--ignore", "hardcoded-secret") == everything - {"hardcoded-secret"}
    repeated = ("--ignore", "hardcoded-secret", "--ignore", "http-no-retry")
    assert rules_found(capsys, *repeated) == everything - {"hardcoded-secret", "http-no-retry"}
    both = ("--select", "disconnected-node,http-no-retry", "--ignore", "http-no-retry")
    assert rules_found(capsys, *both) == {"disconnected-node"}


def test_ignored_errors_do_not_fail_the_check():
    assert main(["--ignore", "hardcoded-secret", str(FIXTURES / "problems.json")]) == 0


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--select", "no-such-rule"], 'unknown rule "no-such-rule"'),
        (["--ignore", ""], 'unknown rule ""'),
        (["--select", "no-trigger", "--ignore", "no-trigger"], "no rules left to check"),
    ],
)
def test_wrong_rule_choice_is_rejected(capsys, args, message):
    with pytest.raises(SystemExit) as caught:
        main([*args, "a.json"])
    assert caught.value.code == 2
    assert message in capsys.readouterr().err


def test_list_rules_needs_no_path(capsys):
    with pytest.raises(SystemExit) as caught:
        main(["--list-rules"])
    assert caught.value.code == 0
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[0] for line in lines] == list(RULES)
    assert lines[0] == "disconnected-node       A node that isn't connected to anything"


def test_every_rule_has_a_description():
    assert list(DESCRIPTIONS) == list(RULES)
    assert all(DESCRIPTIONS.values())


def use_settings(folder, monkeypatch, text):
    write(folder / ".n8nlint.json", text)
    monkeypatch.chdir(folder)


def test_settings_file_ignores_rules(tmp_path, monkeypatch, capsys):
    everything = rules_found(capsys)
    use_settings(tmp_path, monkeypatch, '{"ignore": ["hardcoded-secret"]}')
    assert rules_found(capsys) == everything - {"hardcoded-secret"}
    assert rules_found(capsys, "--ignore", "http-no-retry") == everything - {"hardcoded-secret", "http-no-retry"}
    assert rules_found(capsys, "--select", "hardcoded-secret") == {"hardcoded-secret"}


def test_settings_file_changes_severities_and_the_exit_code(tmp_path, monkeypatch, capsys):
    path = str(FIXTURES / "problems.json")
    use_settings(tmp_path, monkeypatch, '{"severity": {"hardcoded-secret": "warning"}}')
    assert main([path]) == 0
    assert 'warning: "Send to CRM" has a hardcoded value' in capsys.readouterr().out
    use_settings(tmp_path, monkeypatch, '{"severity": {"disconnected-node": "error"}}')
    assert main(["--select", "disconnected-node", path]) == 1


def test_strict_fails_on_warnings(tmp_path, capsys):
    warnings_only = ["--select", "disconnected-node", str(FIXTURES / "problems.json")]
    assert main(warnings_only) == 0
    normal_output = capsys.readouterr().out
    assert main(["--strict", *warnings_only]) == 1
    assert capsys.readouterr().out == normal_output
    write(tmp_path / "clean.json")
    assert main(["--strict", str(tmp_path)]) == 0
    write(tmp_path / "broken.json", "{")
    assert main(["--strict", *warnings_only, str(tmp_path)]) == 2


def test_strict_leaves_out_ignored_warnings():
    path = str(FIXTURES / "problems.json")
    assert main(["--strict", "--select", "disconnected-node,no-trigger", "--ignore", "disconnected-node", path]) == 0


def test_wrong_settings_file_exits_with_2(tmp_path, monkeypatch, capsys):
    use_settings(tmp_path, monkeypatch, '{"ignore": ["no-such-rule"]}')
    assert main([str(FIXTURES / "problems.json")]) == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert '.n8nlint.json: unknown rule "no-such-rule"' in output.err


def test_skip_other_json_skips_files_named_directly(tmp_path, capsys):
    write(tmp_path / "package.json", "{}")
    write(tmp_path / "clean.json")
    paths = [str(tmp_path / "package.json"), str(tmp_path / "clean.json")]
    assert main(["--skip-other-json", *paths]) == 0
    output = capsys.readouterr()
    assert output.out.splitlines() == [f"{paths[1]}: no problems found", "0 errors, 0 warnings in 1 workflow"]
    assert output.err == ""


def test_skip_other_json_prints_nothing_if_no_file_is_a_workflow(tmp_path, capsys):
    write(tmp_path / "package.json", "{}")
    assert main(["--skip-other-json", str(tmp_path / "package.json")]) == 0
    assert capsys.readouterr() == ("", "")


@pytest.mark.parametrize("text", ["{", '{"nodes": [{}]}'])
def test_skip_other_json_still_reports_broken_files(text, tmp_path):
    write(tmp_path / "broken.json", text)
    assert main(["--skip-other-json", str(tmp_path / "broken.json")]) == 2
