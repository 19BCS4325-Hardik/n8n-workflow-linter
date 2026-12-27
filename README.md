# n8n-workflow-linter

A command-line tool that checks exported [n8n](https://n8n.io) workflows for common problems before you share or deploy them. It has no dependencies and never sends your workflows anywhere.

```console
$ n8n-lint lead-sync.json
lead-sync.json: warning: "Old filter" is not connected to anything [disconnected-node]
lead-sync.json: error: "Send to CRM" has a hardcoded value in "X-Api-Key" [hardcoded-secret]
lead-sync.json: warning: no error workflow is set, so failed runs can go unnoticed [no-error-workflow]
```

## Install

You need Python 3.10 or newer.

```sh
git clone https://github.com/19BCS4325-Hardik/n8n-workflow-linter.git
cd n8n-workflow-linter
pip install .
```

## Use

In n8n, open a workflow and choose **Download** from the menu. Then run:

```sh
n8n-lint my-workflow.json
```

The exit code is 0 if there are no errors, 1 if there are, and 2 if a file can't be read. Warnings alone don't fail the check.

## Rules

| Rule | Severity | Finds |
| --- | --- | --- |
| `disconnected-node` | warning | A node that isn't connected to anything |
| `hardcoded-secret` | error | A password, key or token typed into a node |
| `duplicate-node-name` | error | Two or more nodes with the same name |
| `missing-target` | error | A connection to a node that doesn't exist |
| `no-trigger` | warning | A workflow with no active trigger node, so nothing starts it |
| `no-error-workflow` | warning | No error workflow in the settings, so failed runs can go unnoticed. Skipped for workflows that only run by hand |

More are planned in the [roadmap](ROADMAP.md).

## Development

```sh
pip install -e ".[dev]"
pytest
```
