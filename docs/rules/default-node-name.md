# `default-node-name`

Severity: warning

When a default name is already taken, n8n adds a number to it. "HTTP Request1" doesn't say what the node does, which makes the workflow and its expressions hard to follow.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {
      "name": "HTTP Request",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://api.example.com/leads"},
      "retryOnFail": true
    },
    {
      "name": "HTTP Request1",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://crm.example.com/leads"},
      "retryOnFail": true
    }
  ],
  "connections": {
    "Start": {"main": [[{"node": "HTTP Request", "type": "main", "index": 0}]]},
    "HTTP Request": {"main": [[{"node": "HTTP Request1", "type": "main", "index": 0}]]}
  }
}
```

```text
warning: "HTTP Request1" has a default name that doesn't say what it does [default-node-name]
```

## Good

Rename the node in the editor to say what it does.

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
    {
      "name": "Get customers",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://crm.example.com/leads"},
      "retryOnFail": true
    }
  ],
  "connections": {
    "Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]},
    "Get leads": {"main": [[{"node": "Get customers", "type": "main", "index": 0}]]}
  }
}
```

## Good to know

A default name without a number is fine, because there is only one such node. Default names of less common nodes can be missed. Sticky notes and disabled nodes aren't reported.
