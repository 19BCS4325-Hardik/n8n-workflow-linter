# Roadmap

## Rules

- [x] `disconnected-node`: a node that isn't connected to anything
- [x] `hardcoded-secret`: a password, key or token typed into a node
- [x] `duplicate-node-name`: two nodes with the same name
- [x] `missing-target`: a connection to a node that doesn't exist
- [x] `no-trigger`: a workflow with no trigger node
- [x] `no-error-workflow`: no error workflow in the settings
- [x] `http-no-retry`: an HTTP Request node without retry on fail
- [x] `insecure-url`: an `http://` address that isn't local
- [x] `webhook-no-auth`: a webhook without authentication
- [x] `disabled-node`: a disabled node left in the workflow
- [x] `default-node-name`: names like "HTTP Request1"
- [x] `unreachable-node`: connected, but no trigger leads to it
- [x] `unknown-node-reference`: an expression that uses a node that doesn't exist
- [x] `pinned-data`: test data still pinned in the export

## Command line

- [x] Accept folders and search them for workflow files
- [x] Accept exports that hold a list of workflows
- [x] `--format json`
- [x] `--select` and `--ignore` to choose rules
- [x] Settings file (`.n8nlint.json`) for ignored rules and severities
- [x] `--strict` to fail on warnings too
- [x] Summary line with the number of errors and warnings
- [x] `--list-rules` with a short description of each rule
- [x] `--format github` to show problems as GitHub annotations

## Release

- [x] One documentation page per rule, with a bad and a good example
- [ ] Example workflows in `examples/`
- [ ] pre-commit hook
- [ ] Changelog and version 1.0.0
