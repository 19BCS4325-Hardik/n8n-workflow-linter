# Changelog

The version numbers follow [semantic versioning](https://semver.org). A new rule can find problems in workflows that passed before, so it comes with a new minor version.

## 1.0.0 (2027-01-02)

The first release.

### Rules

- Connections: `disconnected-node`, `unreachable-node`, `missing-target` and `no-trigger`
- Names: `duplicate-node-name`, `default-node-name` and `unknown-node-reference`
- Security: `hardcoded-secret`, `insecure-url`, `webhook-no-auth` and `pinned-data`
- Failures: `no-error-workflow` and `http-no-retry`
- Leftovers: `disabled-node`

### Command line

- Checks single files, folders, and exports that hold a list of workflows
- Shows the results as text, JSON (`--format json`) or GitHub annotations (`--format github`)
- Chooses rules with `--select` and `--ignore`, and lists them with `--list-rules`
- Reads ignored rules and severities from `.n8nlint.json`
- Fails on warnings too with `--strict`
- Skips JSON files that aren't workflows with `--skip-other-json`

### Other tools

- A hook for [pre-commit](https://pre-commit.com)
