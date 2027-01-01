# `no-error-workflow`

Severity: warning

When a workflow runs in the background, nobody sees it fail. An error workflow is started by n8n when that happens, and can for example send you a message.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {
      "name": "Every morning",
      "type": "n8n-nodes-base.scheduleTrigger",
      "parameters": {"rule": {"interval": [{"triggerAtHour": 8}]}}
    },
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://api.example.com/leads"},
      "retryOnFail": true
    }
  ],
  "connections": {"Every morning": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}}
}
```

```text
warning: no error workflow is set, so failed runs can go unnoticed [no-error-workflow]
```

## Good

Create a workflow that starts with an **Error Trigger** node. Then open the settings of this workflow and choose it under **Error workflow**. One error workflow can serve many workflows.

```json
{
  "name": "Example",
  "nodes": [
    {
      "name": "Every morning",
      "type": "n8n-nodes-base.scheduleTrigger",
      "parameters": {"rule": {"interval": [{"triggerAtHour": 8}]}}
    },
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://api.example.com/leads"},
      "retryOnFail": true
    }
  ],
  "connections": {"Every morning": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}},
  "settings": {"errorWorkflow": "Xk3vT9qLm2RbWc7d"}
}
```

## Good to know

Workflows that only run by hand aren't reported. Neither are workflows with an Error Trigger of their own.
