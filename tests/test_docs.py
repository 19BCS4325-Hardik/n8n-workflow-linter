"""Runs the linter on the examples in the documentation, so the pages can't drift from the code."""

import json
import re
from pathlib import Path

import pytest

from n8n_linter.report import Result, as_text
from n8n_linter.rules import RULES, run_rules
from n8n_linter.workflow import Workflow

ROOT = Path(__file__).parent.parent
PAGES = ROOT / "docs" / "rules"


def read_page(rule):
    return (PAGES / f"{rule}.md").read_text(encoding="utf-8")


def code_block(page, heading, language):
    section = page.split(f"\n## {heading}\n")[1].split("\n## ")[0]
    (block,) = re.findall(rf"^```{language}\n(.*?)\n```$", section, re.M | re.S)
    return block


def check(example):
    return run_rules(Workflow.from_dict(json.loads(example)))


def test_every_rule_has_a_page():
    assert {path.stem for path in PAGES.glob("*.md")} == set(RULES)


@pytest.mark.parametrize("rule", RULES)
def test_bad_example_gives_the_shown_result_and_nothing_else(rule):
    page = read_page(rule)
    issues = check(code_block(page, "Bad", "json"))
    assert {issue.rule for issue in issues} == {rule}
    assert f"\nSeverity: {issues[0].severity}\n" in page
    *lines, _summary = as_text([Result(Path("bad.json"), "Example", issues)]).splitlines()
    assert [line.removeprefix("bad.json: ") for line in lines] == code_block(page, "Bad", "text").splitlines()


@pytest.mark.parametrize("rule", RULES)
def test_good_example_has_no_problems(rule):
    assert check(code_block(read_page(rule), "Good", "json")) == []


def test_readme_links_to_every_page():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert re.findall(r"^\| \[`([\w-]+)`\]\(docs/rules/\1\.md\) \|", readme, re.M) == list(RULES)


@pytest.mark.parametrize("rule", RULES)
def test_links_between_pages_lead_to_files(rule):
    for target in re.findall(r"\]\(([^)#]+)", read_page(rule)):
        assert (PAGES / target).is_file(), target
