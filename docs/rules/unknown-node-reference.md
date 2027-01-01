# `unknown-node-reference`

Severity: error

An expression or JavaScript code uses a node that isn't in the workflow. n8n stops with an error when it gets there. It often happens when a node is deleted, or when nodes are copied from another workflow.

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
    {
      "name": "Greet",
      "type": "n8n-nodes-base.set",
      "parameters": {"value": "=Hello {{ $('Get lead').item.json.name }}"}
    }
  ],
  "connections": {
    "Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]},
    "Get leads": {"main": [[{"node": "Greet", "type": "main", "index": 0}]]}
  }
}
```

```text
error: "Greet" uses data from "Get lead", which doesn't exist [unknown-node-reference]
```

## Good

Use the node's current name.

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
      "name": "Greet",
      "type": "n8n-nodes-base.set",
      "parameters": {"value": "=Hello {{ $('Get leads').item.json.name }}"}
    }
  ],
  "connections": {
    "Start": {"main": [[{"node": "Get leads", "type": "main", "index": 0}]]},
    "Get leads": {"main": [[{"node": "Greet", "type": "main", "index": 0}]]}
  }
}
```

## Good to know

`$('Name')`, `$items('Name')`, `$node['Name']` and `$node.Name` are checked. Python code and names built from variables aren't, and neither are sticky notes and disabled nodes.
