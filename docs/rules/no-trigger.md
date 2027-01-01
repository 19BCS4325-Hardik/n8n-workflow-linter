# `no-trigger`

Severity: warning

Without a trigger node, nothing starts the workflow.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://api.example.com/leads"},
      "retryOnFail": true
    }
  ],
  "connections": {}
}
```

```text
warning: no active trigger node, so nothing starts this workflow [no-trigger]
```

## Good

Add a trigger that fits, such as a schedule, a webhook or a manual trigger.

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
    }
  ],
  "connections": {"Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}}
}
```

## Good to know

A disabled trigger doesn't count. Workflows with no nodes, or only sticky notes, aren't reported.
