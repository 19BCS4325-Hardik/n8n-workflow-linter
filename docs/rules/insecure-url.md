# `insecure-url`

Severity: warning

Data sent over `http://` isn't encrypted. Anyone between n8n and the server can read or change it, including passwords and keys.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {"url": "http://api.example.com/leads"},
      "retryOnFail": true
    }
  ],
  "connections": {"Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}}
}
```

```text
warning: "Get leads" uses http instead of https for "api.example.com" [insecure-url]
```

## Good

Use the `https://` address. If the service doesn't have one, don't send it anything private.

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

Local addresses aren't reported, such as `localhost`, private IP addresses and names without a dot like `http://ollama:11434`. Proxy settings, sticky notes and disabled nodes aren't checked. The result shows only the host, because the rest of an address can hold a token.
