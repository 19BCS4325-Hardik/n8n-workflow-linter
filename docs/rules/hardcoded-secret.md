# `hardcoded-secret`

Severity: error

An export is plain text. A password, key or token typed into a node can be read by everyone who gets the file, and it stays in the history of a Git repository even after you remove it.

## Bad

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "https://crm.example.com/leads",
        "sendHeaders": true,
        "headerParameters": {
          "parameters": [{"name": "X-Api-Key", "value": "example-not-a-real-key"}]
        }
      },
      "retryOnFail": true
    }
  ],
  "connections": {"Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}}
}
```

```text
error: "Get leads" has a hardcoded value in "X-Api-Key" [hardcoded-secret]
```

## Good

Store the value in an n8n credential and choose it in the node. The export then holds only the credential's ID and name, not the secret. If a real secret was already shared, replace it with a new one as well.

```json
{
  "name": "Example",
  "nodes": [
    {"name": "Start", "type": "n8n-nodes-base.manualTrigger"},
    {
      "name": "Get leads",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "https://crm.example.com/leads",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth"
      },
      "retryOnFail": true,
      "credentials": {"httpHeaderAuth": {"id": "1", "name": "CRM key"}}
    }
  ],
  "connections": {"Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]}}
}
```

## Good to know

The rule goes by the name of the field or header, such as `password`, `apiKey` or `Authorization`, so a secret under another name can be missed. Expressions like `={{ $env.API_KEY }}` aren't reported. The result never shows the value, to keep it out of logs.
