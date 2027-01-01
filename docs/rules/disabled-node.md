# `disabled-node`

Severity: warning

n8n skips a disabled node. They are often left over from testing and easy to miss in a review, so a step everyone expects may not be running.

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
    {"name": "Only new leads", "type": "n8n-nodes-base.filter", "disabled": true}
  ],
  "connections": {
    "Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]},
    "Get leads": {"main": [[{"node": "Only new leads", "type": "main", "index": 0}]]}
  }
}
```

```text
warning: "Only new leads" is disabled, so n8n skips it [disabled-node]
```

## Good

Enable the node if it should run, or delete it.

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

Sticky notes aren't reported. Most other rules leave disabled nodes out, so you won't get several results for one of them.
