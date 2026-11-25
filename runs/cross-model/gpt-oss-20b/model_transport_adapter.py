"""Preserve permissive JSON Schema defaults on the llama.cpp tool route."""
import json

def add_object_defaults(node):
    if isinstance(node, list):
        return sum(add_object_defaults(value) for value in node)
    if not isinstance(node, dict):
        return 0
    changes = int(node.get('type') == 'object' and 'additionalProperties' not in node)
    if changes:
        node['additionalProperties'] = True
    return changes + sum(add_object_defaults(value) for value in node.values())

def adapt_request(body):
    payload = json.loads(body)
    changes = sum(
        add_object_defaults(tool.get('function', {}).get('parameters'))
        for tool in payload.get('tools') or []
    )
    changes += add_object_defaults((payload.get('response_format') or {}).get('json_schema', {}).get('schema'))
    return (json.dumps(payload).encode() if changes else body), changes
