# `unreachable-node`

Severity: warning

Nodes can be connected to each other and still never run, because no active trigger leads to them. Often a connection was removed while changing the workflow and never put back.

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
    {"name": "Only new leads", "type": "n8n-nodes-base.filter"},
    {"name": "Set owner", "type": "n8n-nodes-base.set"}
  ],
  "connections": {
    "Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]},
    "Only new leads": {"main": [[{"node": "Set owner", "type": "main", "index": 0}]]}
  }
}
```

```text
warning: "Only new leads" never runs, because no active trigger leads to it [unreachable-node]
warning: "Set owner" never runs, because no active trigger leads to it [unreachable-node]
```

## Good

Connect the nodes to the rest of the workflow, or delete them.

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
    {"name": "Only new leads", "type": "n8n-nodes-base.filter"},
    {"name": "Set owner", "type": "n8n-nodes-base.set"}
  ],
  "connections": {
    "Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]},
    "Get leads": {"main": [[{"node": "Only new leads", "type": "main", "index": 0}]]},
    "Only new leads": {"main": [[{"node": "Set owner", "type": "main", "index": 0}]]}
  }
}
```

## Good to know

Nodes with no connections at all are left to [`disconnected-node`](disconnected-node.md), and workflows without an active trigger to [`no-trigger`](no-trigger.md). Models, memory and tools count as reached if their agent is.
