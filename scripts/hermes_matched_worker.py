"""Run the installed Hermes agent with benchmark-registered tools in its sandbox."""

from functools import partial
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
import threading

import yaml

from base_worker import MODEL, Relay, UnixConnection, preflight, write_json


def call_tool(name, arguments, **context):
    connection = UnixConnection('tools', timeout=80)
    try:
        path = '/tools/probe' if context.get('benchmark_probe') else '/tools/call'
        connection.request('POST', path, json.dumps({'name': name, 'arguments': arguments}))
        response = connection.getresponse()
        return response.read().decode()
    finally:
        connection.close()


def main():
    if '--preflight' in sys.argv:
        preflight()
        return
    assert not Path('/home/patrick').exists()
    assert not any(name.endswith('_API_KEY') for name in os.environ)
    settings = json.loads(Path('/lab/matched.json').read_text())
    out = Path('/out')
    home = Path(os.environ['HERMES_HOME'])
    home.mkdir()
    server = ThreadingHTTPServer(('127.0.0.1', 0), Relay)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/v1'
    (home/'config.yaml').write_text(yaml.safe_dump({
        'model': {'default': MODEL, 'provider': 'custom', 'api_mode': 'chat_completions',
                  'api_key': 'sandbox-bridge', 'base_url': url},
        'tools': {'tool_search': {'enabled': 'off'}},
        'auxiliary': {'title_generation': {'enabled': False}},
        'memory': {'memory_enabled': False, 'user_profile_enabled': False},
        'plugins': {'enabled': []}, 'telemetry': {'enabled': False},
    }))
    sys.path.insert(0, '/usr/local/lib/hermes-agent')
    from model_tools import get_tool_definitions
    from run_agent import AIAgent
    from tools.registry import registry
    import toolsets

    toolset = 'matched_benchmark'
    for name, schema in settings['tools'].items():
        registry.register(name=name, toolset=toolset, schema=schema,
                          handler=partial(call_tool, name), check_fn=lambda: True, override=True)
    toolsets.TOOLSETS[toolset] = {'description': 'Supplied synthetic benchmark tools',
                                 'tools': list(settings['tools']), 'includes': []}
    actual = get_tool_definitions(enabled_toolsets=[toolset], quiet_mode=True)
    assert {tool['function']['name'] for tool in actual} == settings['tools'].keys()
    for tool in actual:
        fn = tool['function']
        seen = dict(fn['parameters'])
        expected = dict(settings['tools'][fn['name']]['parameters'])
        seen.setdefault('required', [])
        expected.setdefault('required', [])
        assert seen == expected, (fn['name'], seen, expected)
    probe = registry.dispatch(next(iter(settings['tools'])), {}, benchmark_probe=True)
    assert json.loads(probe) == {'benchmark_probe': True}, probe
    write_json(out/'tool-schemas.json', actual)
    agent = AIAgent(base_url=url, api_key='sandbox-bridge', model=MODEL,
                    provider='custom', requested_provider='custom', api_mode='chat_completions',
                    enabled_toolsets=[toolset], max_iterations=settings['budget'], quiet_mode=True,
                    skip_context_files=True, load_soul_identity=False, skip_memory=True,
                    skip_background_review=True, fallback_model=None)
    agent.suppress_status_output = True
    try:
        result = agent.run_conversation((out/'prompt.txt').read_text())
        write_json(out/'hermes-result.json', result)
    finally:
        agent.close()
        server.shutdown()


if __name__ == '__main__':
    main()
