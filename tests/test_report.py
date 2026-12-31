from pathlib import Path

from n8n_linter.issue import Issue
from n8n_linter.report import Result, as_github


def annotation(issue, path="a.json", in_list=False):
    return as_github([Result(Path(path), "Lead: sync", [issue], in_list)]).splitlines()[0]


def test_annotation_escapes_special_characters():
    issue = Issue("some-rule", "error", "is wrong", "100%, a:b\r\n::error::c")
    assert annotation(issue, "a,b:c%.json") == (
        '::error file=a%2Cb%3Ac%25.json,title=some-rule::"100%25, a:b%0D%0A::error::c" is wrong'
    )


def test_annotation_names_the_workflow_only_in_lists():
    issue = Issue("some-rule", "warning", "something is missing")
    assert annotation(issue) == "::warning file=a.json,title=some-rule::something is missing"
    assert annotation(issue, in_list=True) == "::warning file=a.json,title=some-rule::Lead: sync: something is missing"
