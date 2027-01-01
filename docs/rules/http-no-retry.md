# `http-no-retry`

Severity: warning

Requests often fail for reasons that pass quickly, like a short network problem. Without a retry, one such failure stops the whole run.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "https://api.example.com/leads"}
    }
  ],
  "connections": {"Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}}
}
```

```text
warning: "Get leads" doesn't retry when the request fails [http-no-retry]
```

## Good

Turn on **Retry On Fail** in the node's settings.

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

POST and PATCH requests aren't reported, because repeating them could create or change something twice. Turn on retries there only if the service handles repeated requests safely. Disabled nodes aren't reported either.
