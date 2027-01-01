# `missing-target`

Severity: error

A connection leads to a node that isn't in the workflow. This normally happens when an export is edited by hand and a node is renamed or deleted without changing its connections.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {"name": "Set owner", "type": "n8n-nodes-base.set"}
  ],
  "connections": {
    "Start": {"main": [[{"node": "Set owner", "type": "main", "index": 0}]]},
    "Set owner": {"main": [[{"node": "Save lead", "type": "main", "index": 0}]]}
  }
}
```

```text
error: "Set owner" connects to "Save lead", which doesn't exist [missing-target]
```

## Good

Remove the connection, or change it to the node's current name.

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {"name": "Set owner", "type": "n8n-nodes-base.set"}
  ],
  "connections": {"Start": {"main": [[{"node": "Set owner", "type": "main", "index": 0}]]}}
}
```

## Good to know

Connections between AI nodes, such as a model and its agent, are checked too.
