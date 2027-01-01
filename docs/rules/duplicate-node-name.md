# `duplicate-node-name`

Severity: error

n8n finds nodes by their name. If two nodes share one, connections and expressions can't tell them apart. The editor doesn't allow this, so it normally comes from editing an export by hand or with a script.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {"name": "Set fields", "type": "n8n-nodes-base.set"},
    {"name": "Set fields", "type": "n8n-nodes-base.set"}
  ],
  "connections": {"Start": {"main": [[{"node": "Set fields", "type": "main", "index": 0}]]}}
}
```

```text
error: "Set fields" is the name of 2 nodes [duplicate-node-name]
```

## Good

Give every node its own name, and update the connections and expressions that use it.

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {"name": "Set name", "type": "n8n-nodes-base.set"},
    {"name": "Set owner", "type": "n8n-nodes-base.set"}
  ],
  "connections": {
    "Start": {"main": [[{"node": "Set name", "type": "main", "index": 0}]]},
    "Set name": {"main": [[{"node": "Set owner", "type": "main", "index": 0}]]}
  }
}
```

## Good to know

Names that differ only in upper and lower case count as different.
