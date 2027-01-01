# `disconnected-node`

Severity: warning

A node with no connections never runs as part of the workflow. It is usually left over from an earlier version, or someone forgot to connect it.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://api.example.com/leads"},
      "retryOnFail": true
    },
    {"name": "Old filter", "type": "n8n-nodes-base.filter"}
  ],
  "connections": {"Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}}
}
```

```text
warning: "Old filter" is not connected to anything [disconnected-node]
```

## Good

Connect the node, or delete it if it isn't needed.

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://api.example.com/leads"},
      "retryOnFail": true
    },
    {"name": "Only new leads", "type": "n8n-nodes-base.filter"}
  ],
  "connections": {
    "Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]},
    "Get leads": {"main": [[{"node": "Only new leads", "type": "main", "index": 0}]]}
  }
}
```

## Good to know

Sticky notes, disabled nodes and workflows with only one node aren't reported.
