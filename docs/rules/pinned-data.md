# `pinned-data`

Severity: warning

Pinned data is often copied from a real run, and it is part of the export. Anyone you share the file with can read it. n8n doesn't use pinned data in production, so the workflow doesn't need it there.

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
    }
  ],
  "connections": {"Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}},
  "pinData": {"Get leads": [{"json": {"name": "Test Person", "email": "test@example.com"}}]}
}
```

```text
warning: "Get leads" has pinned test data, which is shared with the export [pinned-data]
```

## Good

Open the node, choose **Unpin** in its output, and export the workflow again.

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

Disabled nodes are reported too, because their data is still in the file. If the data is made up and you want to keep it, you can [ignore the rule](../../README.md#choosing-rules).
