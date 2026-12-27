# Roadmap

## Rules

- [x] `disconnected-node`: a node that isn't connected to anything
- [x] `hardcoded-secret`: a password, key or token typed into a node
- [x] `duplicate-node-name`: two nodes with the same name
- [ ] `missing-target`: a connection to a node that doesn't exist
- [ ] `no-trigger`: a workflow with no trigger node
- [ ] `no-error-workflow`: no error workflow in the settings
- [ ] `http-no-retry`: an HTTP Request node without retry on fail
- [ ] `insecure-url`: an `http://` address that isn't local
- [ ] `webhook-no-auth`: a webhook without authentication
- [ ] `disabled-node`: a disabled node left in the workflow
- [ ] `default-node-name`: names like "HTTP Request1"
- [ ] `unreachable-node`: connected, but no trigger leads to it
- [ ] `unknown-node-reference`: an expression that uses a node that doesn't exist
- [ ] `pinned-data`: test data still pinned in the export

## Command line

- [ ] Accept folders and search them for workflow files
- [ ] Accept exports that hold a list of workflows
- [ ] `--format json`
- [ ] `--select` and `--ignore` to choose rules
- [ ] Settings file (`.n8nlint.json`) for ignored rules and severities
- [ ] `--strict` to fail on warnings too
- [ ] Summary line with the number of errors and warnings
- [ ] `--list-rules` with a short description of each rule
- [ ] `--format github` to show problems as GitHub annotations

## Release

- [ ] One documentation page per rule, with a bad and a good example
- [ ] Example workflows in `examples/`
- [ ] pre-commit hook
- [ ] Changelog and version 1.0.0
