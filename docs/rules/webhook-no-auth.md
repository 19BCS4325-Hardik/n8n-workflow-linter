# `webhook-no-auth`

Severity: warning

Anyone who learns the address of an open webhook can start the workflow and send it any data they like.

## Bad

```json
{
  "name": "Example",
  "nodes": [{"name": "New lead", "type": "n8n-nodes-base.webhook", "parameters": {"path": "leads"}}],
  "connections": {},
  "settings": {"errorWorkflow": "Xk3vT9qLm2RbWc7d"}
}
```

```text
warning: "New lead" accepts requests from anyone, without authentication [webhook-no-auth]
```

## Good

Choose a method under **Authentication** in the Webhook node, and set up the sender to match.

```json
{
  "name": "Example",
  "nodes": [
    {
      "name": "New lead",
      "type": "n8n-nodes-base.webhook",
      "parameters": {"path": "leads", "authentication": "headerAuth"},
      "credentials": {"httpHeaderAuth": {"id": "2", "name": "Lead form key"}}
    }
  ],
  "connections": {},
  "settings": {"errorWorkflow": "Xk3vT9qLm2RbWc7d"}
}
```

## Good to know

Webhooks with an IP allowlist and disabled webhooks aren't reported. Some services can't log in to a webhook and sign their requests instead. If your workflow checks that signature, you can [ignore the rule](../../README.md#choosing-rules).
