# Examples

Three workflow exports to try the linter on. The addresses, IDs and credential names in them are made up.

| File | What it shows |
| --- | --- |
| [`support-tickets-with-problems.json`](support-tickets-with-problems.json) | A small workflow with ten common problems |
| [`support-tickets.json`](support-tickets.json) | The same workflow with the problems fixed |
| [`error-alert.json`](error-alert.json) | An error workflow, which emails the team when another workflow fails |

Run this in this folder:

```console
$ n8n-lint support-tickets-with-problems.json
support-tickets-with-problems.json: warning: "Old priority check" is not connected to anything [disconnected-node]
support-tickets-with-problems.json: error: "HTTP Request1" has a hardcoded value in "X-Api-Key" [hardcoded-secret]
support-tickets-with-problems.json: warning: no error workflow is set, so failed runs can go unnoticed [no-error-workflow]
support-tickets-with-problems.json: warning: "HTTP Request1" doesn't retry when the request fails [http-no-retry]
support-tickets-with-problems.json: warning: "HTTP Request1" uses http instead of https for "crm.example.com" [insecure-url]
support-tickets-with-problems.json: warning: "New ticket" accepts requests from anyone, without authentication [webhook-no-auth]
support-tickets-with-problems.json: warning: "Email me a copy" is disabled, so n8n skips it [disabled-node]
support-tickets-with-problems.json: warning: "HTTP Request1" has a default name that doesn't say what it does [default-node-name]
support-tickets-with-problems.json: error: "Email on-call" uses data from "Look up customer", which doesn't exist [unknown-node-reference]
support-tickets-with-problems.json: warning: "New ticket" has pinned test data, which is shared with the export [pinned-data]
2 errors, 8 warnings in 1 workflow
```

The names in brackets are the rules. Each [rule page](../docs/rules) explains why it matters and how to fix it.

The fixed version and the error workflow pass:

```console
$ n8n-lint support-tickets.json error-alert.json
support-tickets.json: no problems found
error-alert.json: no problems found
0 errors, 0 warnings in 2 workflows
```

## In n8n

You can import the files to see them in the editor. Choose your own credentials in the nodes before you run them.

`support-tickets.json` names its error workflow by ID, in `errorWorkflow` under `settings`. IDs differ between n8n instances, so after importing both files, open the settings of "Support tickets" and choose "Error alert" as the error workflow.
