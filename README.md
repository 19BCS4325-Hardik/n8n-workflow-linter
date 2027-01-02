# n8n-workflow-linter

A command-line tool that checks exported [n8n](https://n8n.io) workflows for common problems before you share or deploy them. It has no dependencies and never sends your workflows anywhere.

```console
$ n8n-lint lead-sync.json
lead-sync.json: warning: "Old filter" is not connected to anything [disconnected-node]
lead-sync.json: error: "Send to CRM" has a hardcoded value in "X-Api-Key" [hardcoded-secret]
lead-sync.json: warning: no error workflow is set, so failed runs can go unnoticed [no-error-workflow]
lead-sync.json: warning: "Send to CRM" doesn't retry when the request fails [http-no-retry]
lead-sync.json: warning: "Webhook" accepts requests from anyone, without authentication [webhook-no-auth]
1 error, 4 warnings in 1 workflow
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

No workflow at hand? The [`examples`](examples) folder has one with problems and a fixed version of it.

You can pass several files, or a folder to check every workflow in it and its subfolders:

```sh
n8n-lint workflows/
```

Exports from n8n's own command line work too. `n8n export:workflow --all --output=all.json` puts every workflow in one file as a list, and the results then show the workflow's name after the file name:

```console
$ n8n-lint all.json
all.json (Lead sync): warning: "Old filter" is not connected to anything [disconnected-node]
all.json (Daily report): no problems found
0 errors, 1 warning in 2 workflows
```

In a folder, JSON files that aren't workflows are skipped, and so are hidden files, hidden folders and `node_modules`. A file with broken JSON is still reported. With `--skip-other-json`, files you name directly are skipped in the same way, which helps when another tool picks the files.

The last line counts the errors and warnings in all the workflows that could be checked.

The exit code is 0 if there are no errors, 1 if there are, and 2 if a file can't be read, a folder has no workflows, or an option or the settings file is wrong. Warnings alone don't fail the check, unless you add `--strict`:

```sh
n8n-lint --strict workflows/
```

This only changes the exit code. Warnings are still shown as warnings.

### Choosing rules

Use `--select` to check only some [rules](#rules), or `--ignore` to leave some out. Separate several names with commas:

```sh
n8n-lint --select hardcoded-secret,pinned-data my-workflow.json
n8n-lint --ignore no-error-workflow workflows/
```

`n8n-lint --list-rules` shows every rule name with a short description.

If you use both, `--ignore` is applied after `--select`. A name that isn't a rule is an error, so a typo can't turn a check off without you noticing.

### Settings file

To keep your choices, put a file named `.n8nlint.json` in the folder where you run `n8n-lint`:

```json
{
  "ignore": ["default-node-name"],
  "severity": {
    "no-error-workflow": "error",
    "missing-target": "warning"
  }
}
```

`ignore` leaves rules out. `severity` turns a rule's problems into an `error` or a `warning`, which also decides whether they fail the check. Both are optional.

`--ignore` adds to the rules ignored in the file. `--select` replaces that list, so you can still run an ignored rule by naming it. Severities from the file always apply.

### JSON output

Use `--format json` to read the results from a script. It prints one list with an entry for each problem, or an empty list if there are none:

```console
$ n8n-lint --format json lead-sync.json
[
  {
    "file": "lead-sync.json",
    "workflow": "Lead sync",
    "node": "Old filter",
    "rule": "disconnected-node",
    "severity": "warning",
    "message": "is not connected to anything"
  },
  ...
]
```

`node` is `null` when the problem is about the whole workflow. Files that can't be read are reported on stderr, so check for exit code 2 as well.

### GitHub Actions

Use `--format github` to show each problem as an annotation on the workflow file, in the run and in pull requests. For example, in `.github/workflows/n8n-lint.yml`, if your workflows are in a folder named `workflows`:

```yaml
name: Check n8n workflows

on: [push, pull_request]

permissions:
  contents: read

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - run: pip install git+https://github.com/19BCS4325-Hardik/n8n-workflow-linter.git
      - run: n8n-lint --format github workflows/
```

Run it from the top folder of the repository, so that GitHub can match the file names. Annotations belong to the whole file, not to a line. GitHub limits how many it shows for each step, but the log always has all of them. Files that can't be read are only reported in the log.

### pre-commit

With [pre-commit](https://pre-commit.com), the linter checks the workflows you changed every time you commit, and stops the commit if it finds an error. Add this to `.pre-commit-config.yaml` in the repository that holds your workflows:

```yaml
repos:
  - repo: https://github.com/19BCS4325-Hardik/n8n-workflow-linter
    rev: main
    hooks:
      - id: n8n-lint
```

Then run:

```sh
pre-commit autoupdate --bleeding-edge
pre-commit install
```

The first command replaces `main` with the newest commit, so that everyone who uses the repository runs the same version. Run it again when you want to update.

The hook skips JSON files that aren't workflows. Options go in `args`, for example `args: [--strict]` to stop the commit on warnings too. A `.n8nlint.json` in the top folder of the repository is used as well.

## Rules

Each rule has a page with a bad and a good example. The examples are short: a real export has more fields, like the position of each node.

| Rule | Severity | Finds |
| --- | --- | --- |
| [`disconnected-node`](docs/rules/disconnected-node.md) | warning | A node that isn't connected to anything |
| [`hardcoded-secret`](docs/rules/hardcoded-secret.md) | error | A password, key or token typed into a node |
| [`duplicate-node-name`](docs/rules/duplicate-node-name.md) | error | Two or more nodes with the same name |
| [`missing-target`](docs/rules/missing-target.md) | error | A connection to a node that doesn't exist |
| [`no-trigger`](docs/rules/no-trigger.md) | warning | A workflow with no active trigger node, so nothing starts it |
| [`no-error-workflow`](docs/rules/no-error-workflow.md) | warning | No error workflow in the settings, so failed runs can go unnoticed. Skipped for workflows that only run by hand |
| [`http-no-retry`](docs/rules/http-no-retry.md) | warning | An HTTP Request node with **Retry On Fail** turned off. Skipped for POST and PATCH, where a retry could create or change something twice |
| [`insecure-url`](docs/rules/insecure-url.md) | warning | An `http://` address, which sends data unencrypted. Local addresses and proxy settings are fine |
| [`webhook-no-auth`](docs/rules/webhook-no-auth.md) | warning | A Webhook node with **Authentication** set to None. Skipped if the node has an IP allowlist |
| [`disabled-node`](docs/rules/disabled-node.md) | warning | A disabled node left in the workflow. Remove it, or enable it if it should run |
| [`default-node-name`](docs/rules/default-node-name.md) | warning | A numbered default name like "HTTP Request1". A single "HTTP Request" is fine. Default names of less common nodes can be missed |
| [`unreachable-node`](docs/rules/unreachable-node.md) | warning | A node that is connected, but that no active trigger leads to. Skipped if the workflow has no active trigger at all, which `no-trigger` reports |
| [`unknown-node-reference`](docs/rules/unknown-node-reference.md) | error | An expression or JavaScript code that uses a node that doesn't exist, like `$('Old name')`. Python code and names built from variables aren't checked |
| [`pinned-data`](docs/rules/pinned-data.md) | warning | A node with test data still pinned. The data is part of the export, so anyone you share the file with can read it |

The [changelog](CHANGELOG.md) lists what each version added. `n8n-lint --version` shows the version you have.

## Development

```sh
pip install -e ".[dev]"
pytest
```
