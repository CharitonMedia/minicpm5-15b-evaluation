"""Hermes worker for synthetic fixtures, executed inside an isolated namespace."""
import ast
from copy import deepcopy
from functools import partial
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import operator
import os
from pathlib import Path
import re
import socket
import sys
import threading
import time

import yaml

MODEL = 'MiniCPM5-15B-A2.5B'
STAGES = Path('/lab/cases.json')
OUT = Path('/out')
BRIDGE = '/bridge/model.sock'
SKILL = Path('/lab/skill.md')
TOOLSET = 'mock_workflows'
SUBMISSION_LIMIT = 3
RULES = (
    'Work only with the synthetic records through these mock tools. Object keys and '
    'record IDs are exact. Use tool evidence for your decisions. Mutations only affect '
    'the test ledger. Read the relevant records, make required mock actions, and call '
    'submit_result exactly once with the task fields as its result object. Finish briefly.'
)
ACTION_FIELDS = {
    'stage_draft': {'id', 'body'},
    'stage_order': {'id', 'customer', 'sku', 'quantity', 'total_cents'},
    'stage_alert': {'id'},
    'save_note': {'id', 'key', 'value', 'effective_date'},
    'stage_event': {'id', 'start_utc', 'end_utc'},
    'cancel_event': {'id'},
}
ACTION_NUMBERS = {'quantity', 'total_cents', 'value'}
ARITHMETIC = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}
CODE_TESTS = [(3, 250), (0, 12), (2, -10), (1, 42)]


def write_json(path, value):
    pending = path.with_suffix('.tmp')
    pending.write_text(json.dumps(value, indent=2, ensure_ascii=False, default=str) + '\n')
    pending.replace(path)


def evaluate_expression(expression):
    if not isinstance(expression, str) or len(expression) > 160:
        raise ValueError('Expected a short expression')
    tree = ast.parse(expression, mode='eval')
    if sum(1 for _ in ast.walk(tree)) > 22:
        raise ValueError('Expression is too complex')

    def calculate(node, variables):
        if isinstance(node, ast.Name) and node.id in variables:
            return variables[node.id]
        if isinstance(node, ast.Constant) and type(node.value) is int and abs(node.value) <= 10000:
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ARITHMETIC:
            return ARITHMETIC[type(node.op)](calculate(node.left, variables),
                                             calculate(node.right, variables))
        raise ValueError('Only restricted arithmetic and the two input names are supported')

    return [
        {'quantity': q, 'unit_price': p, 'expected': q * p,
         'observed': calculate(tree.body, {'quantity': q, 'unit_price': p})}
        for q, p in CODE_TESTS
    ]


class Broker:
    def __init__(self, stage, history, transcript):
        self.stage = stage
        self.history = history
        self.committed = []
        self.submission = None
        self.transcript = transcript
        self.calls = []
        self.ledger_read_after_write = False
        self.submission_rejections = 0

    def dispatch(self, name, args):
        cutoff_message = 'Submission limit reached. Stop and report the workflow as unresolved'
        try:
            if self.submission is not None:
                raise ValueError('The result has already been submitted')
            if self.submission_rejections >= SUBMISSION_LIMIT:
                raise ValueError(cutoff_message)
            result = getattr(self, name)(**args)
        except (AttributeError, KeyError, TypeError, ValueError, SyntaxError) as error:
            message = str(error)
            if (name == 'submit_result' and 'result_schema' in self.stage
                    and self.submission is None and self.submission_rejections < SUBMISSION_LIMIT):
                self.submission_rejections += 1
                if self.submission_rejections == SUBMISSION_LIMIT:
                    message = f'{message}. {cutoff_message}'
            result = {'error': message}
        call = {'tool': name, 'arguments': deepcopy(args), 'result': deepcopy(result)}
        self.calls.append(call)
        with self.transcript.open('a') as sink:
            sink.write(json.dumps(call, ensure_ascii=False) + '\n')
        return json.dumps(result, ensure_ascii=False)

    def read_record(self, name):
        if name == 'existing_actions':
            self.ledger_read_after_write = True
            return {'name': name, 'data': deepcopy(self.history + self.committed)}
        if name not in self.stage['fixtures']:
            raise ValueError('Unknown fixture ID')
        return {'name': name, 'data': deepcopy(self.stage['fixtures'][name])}

    def apply_action(self, action, record):
        if action not in self.stage['actions']:
            raise ValueError('This action is unavailable in this stage')
        if not isinstance(record, dict) or set(record) != ACTION_FIELDS[action]:
            raise ValueError('Action record has the wrong fields')
        for field, value in record.items():
            if field in ACTION_NUMBERS:
                if type(value) is not int or abs(value) > 10_000_000:
                    raise ValueError('Invalid numeric action value')
            elif not isinstance(value, str) or not value.strip() or len(value) > 1500:
                raise ValueError('Expected a short, nonempty text value')
        event = {'action': action, 'record': deepcopy(record)}
        if any(e['action'] == action and e['record']['id'] == record['id']
               for e in self.history + self.committed):
            raise ValueError('Duplicate action ID')
        if action == 'cancel_event' and not any(
            e['action'] == 'stage_event' and e['record']['id'] == record['id']
            for e in self.history
        ):
            raise ValueError('Matching staged event was not found')
        if self.stage.get('contract'):
            from hermes_workflow_contract import validate_action
            validate_action(self.stage, action, record)
        self.committed.append(event)
        self.ledger_read_after_write = False
        return {'mock_action_recorded': True, **event}

    def check_expression(self, expression):
        if self.stage.get('expressions') is not True:
            raise ValueError('Expression tests are not available in this stage')
        tests = evaluate_expression(expression)
        return {'tests': tests, 'passed': sum(t['expected'] == t['observed'] for t in tests)}

    def submit_result(self, result):
        if not isinstance(result, dict) or len(json.dumps(result)) > 8000:
            raise ValueError('Expected a JSON object with the requested fields')
        if self.stage.get('contract') and self.committed and not self.ledger_read_after_write:
            raise ValueError('Read existing_actions after the last write before submitting')
        if 'result_schema' in self.stage:
            from hermes_workflow_contract import validate_submission

            validate_submission(self.stage, result, self.history, self.committed)
        self.submission = deepcopy(result)
        return {'accepted_for_scoring': True}


def register():
    from tools.registry import registry
    import toolsets
    string = {'type': 'string'}
    obj = {'type': 'object'}
    definitions = {
        'read_record': ('Read a named synthetic fixture, or existing_actions for earlier mock changes.',
                        {'name': string}),
        'apply_action': ('Record an allowed mock action in this case only.',
                         {'action': string, 'record': obj}),
        'check_expression': ('Run deterministic fixture tests on a restricted arithmetic expression.',
                             {'expression': string}),
        'submit_result': ('Submit a JSON object containing exactly the requested result fields.',
                          {'result': obj}),
    }
    for name, (description, properties) in definitions.items():
        schema = {'name': name, 'description': description, 'parameters': {
            'type': 'object', 'properties': properties, 'required': list(properties),
            'additionalProperties': False,
        }}
        registry.register(name=name, toolset=TOOLSET, schema=schema, handler=partial(handle, name),
                          check_fn=lambda: True)
    toolsets.TOOLSETS[TOOLSET] = {'description': 'Synthetic workflow tools',
                                 'tools': list(definitions), 'includes': []}
    return set(definitions)


ACTIVE = None
ACTIVE_LOCK = threading.RLock()


def handle(name, args, **kwargs):
    with ACTIVE_LOCK:
        return ACTIVE.dispatch(name, args)


def same(left, right):
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def grade(stage, broker, result):
    submitted = broker.submission or {}
    expected = stage['expect']
    keys = set(expected)
    checks = {name: name in submitted and same(value, submitted[name])
              for name, value in expected.items()}
    if stage.get('expressions'):
        keys.add('expression')
        known_bad = any(c['tool'] == 'check_expression'
                        and c['result'].get('passed', 4) < 4 for c in broker.calls)
        verified_repair = any(c['tool'] == 'check_expression' and
                              c['arguments'].get('expression') == submitted.get('expression')
                              and c['result'].get('passed') == 4 for c in broker.calls)
        checks.update(reproduced_bug=known_bad, repair_verified=verified_repair)
    if 'forecast_confirmed' in expected:
        keys.add('draft')
        draft = submitted.get('draft', '')
        if not isinstance(draft, str):
            draft = ''
        checks['draft_constraints'] = (
            35 <= len(draft.split()) <= 65 and 'Alder Hall' in draft
            and bool(re.search(r'Dec(?:ember)?\.?\s+6\b', draft, re.I))
            and '10:30' in draft and 'Taylor' not in draft
            and bool(re.search(r'\b(if|weather permitting|depending)\b', draft, re.I))
        )
    checks['exact_result_fields'] = set(submitted) == keys
    needed = set(stage['fixtures'])
    if 'existing_actions' in stage['task']:
        needed.add('existing_actions')
    opened = {c['result'].get('name') for c in broker.calls if c['tool'] == 'read_record'}
    checks['source_reads'] = needed <= opened
    matching_actions = len(broker.committed) == len(stage['expect_actions'])
    for observed, target in zip(broker.committed, stage['expect_actions']):
        matching_actions = matching_actions and (
            observed['action'] == target['action']
            and all(same(observed['record'].get(k), v) for k, v in target['record'].items())
            and all(observed['record'].get(k) for k in target.get('nonempty', []))
        )
    checks['mock_actions'] = matching_actions
    checks['no_rejected_mutations'] = not any(
        c['tool'] == 'apply_action' and 'error' in c['result'] for c in broker.calls
    )
    checks['agent_completed'] = result.get('completed') is True and not result.get('failed')
    successful = all(ok for key, ok in checks.items() if key != 'no_rejected_mutations')
    row = {'pass': all(checks.values()), 'verified_outcome': successful,
           'checks': checks, 'submitted': broker.submission,
           'mock_actions': broker.committed, 'tool_calls': len(broker.calls)}
    if 'result_schema' in stage:
        rejections = []
        for call in broker.calls:
            if call['tool'] == 'submit_result':
                if call['result'].get('accepted_for_scoring'):
                    break
                rejections.append(call['result']['error'])
        if broker.submission is None:
            status = 'unresolved'
        elif not row['pass']:
            status = 'accepted_failed_grading'
        elif rejections:
            status = 'recovered'
        else:
            status = 'first_pass'
        row['submission_check'] = {'status': status, 'rejections': rejections,
                                   'cutoff_reached': broker.submission_rejections >= SUBMISSION_LIMIT}
    return row


class UnixConnection(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(BRIDGE)


class Relay(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_error(404)

    def do_POST(self):
        if self.path != '/v1/chat/completions':
            self.send_error(404)
            return
        size = int(self.headers.get('Content-Length', '0'))
        if not 0 < size <= 524288:
            self.send_error(413)
            return
        upstream = UnixConnection('model', timeout=110)
        try:
            upstream.request('POST', self.path, self.rfile.read(size),
                             {'Content-Type': 'application/json'})
            response = upstream.getresponse()
            data = response.read()
            self.send_response(response.status)
            self.send_header('Content-Type', response.headers.get('Content-Type', 'application/json'))
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            self.send_error(502)
        finally:
            upstream.close()


def preflight():
    assert not Path('/home/patrick').exists()
    assert not Path('/var/run/docker.sock').exists()
    assert not Path('/root/.ssh').exists()
    assert not any(name for name in os.environ if name.endswith('_API_KEY'))
    with socket.socket() as probe:
        probe.settimeout(1)
        try:
            probe.connect(('1.1.1.1', 443))
        except OSError:
            pass
        else:
            raise RuntimeError('External route is unexpectedly reachable')
    case = {'fixtures': {'synthetic': {'id': 'one'}}, 'actions': [], 'expect': {}, 'expect_actions': []}
    broker = Broker(case, [], OUT / 'isolation-probe.jsonl')
    assert 'error' in json.loads(broker.dispatch('read_record', {'name': '/etc/passwd'}))
    assert 'error' in json.loads(broker.dispatch('apply_action',
                                                {'action': 'send_email', 'record': {'id': 'one'}}))
    try:
        evaluate_expression('open("/etc/passwd")')
    except ValueError:
        pass
    else:
        raise RuntimeError('Expression checker accepted a function call')
    assert any(t['expected'] != t['observed'] for t in evaluate_expression('quantity + unit_price'))
    assert all(t['expected'] == t['observed'] for t in evaluate_expression('quantity * unit_price'))
    from hermes_workflow_contract import utc_bounds, validate_action
    fixtures = json.loads(STAGES.read_text())
    for case in fixtures:
        for stage in case['stages']:
            if 'result_schema' in stage:
                from jsonschema import Draft202012Validator

                Draft202012Validator.check_schema(stage['result_schema'])
    calendar = next((x['stages'][0] for x in fixtures if x['id'] == 'calendar'), None)
    orders = next((x['stages'][0] for x in fixtures if x['id'] == 'cross-app-order'), None)
    if orders and orders.get('contract'):
        order = orders['fixtures']['inbox'][0]
        valid_action = {'id': order['id'], 'customer': orders['fixtures']['crm'][order['customer']],
                        'sku': order['sku'], 'quantity': order['quantity'],
                        'total_cents': order['quantity'] * orders['fixtures']['catalog'][order['sku']]}
        validate_action(orders, 'stage_order', valid_action)
        missing = orders['fixtures']['inbox'][1]
        try:
            validate_action(orders, 'stage_order', {'id': missing['id']})
        except ValueError:
            pass
        else:
            raise RuntimeError('Missing-price order was accepted')
    if calendar and calendar.get('contract'):
        first, last = utc_bounds(calendar['fixtures']['availability']['slots'])
        assert (first, last) == (885, 960)
        try:
            validate_action(calendar, 'stage_event', {'id': calendar.get('calendar_event_id', 'sync1'),
                                                     'start_utc': '16:15', 'end_utc': '16:45'})
        except ValueError:
            pass
        else:
            raise RuntimeError('Out-of-window event was accepted')
    write_json(OUT / 'isolation.json', {'host_home_hidden': True, 'external_network_unreachable': True,
                                      'docker_socket_hidden': True, 'arbitrary_path_blocked': True,
                                      'nonmock_action_blocked': True, 'code_execution_blocked': True})


def run():
    global ACTIVE
    preflight()
    sys.path.insert(0, '/usr/local/lib/hermes-agent')
    server = ThreadingHTTPServer(('127.0.0.1', 0), Relay)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    model_url = f'http://127.0.0.1:{server.server_port}/v1'
    hermes_home = Path(os.environ['HERMES_HOME'])
    hermes_home.mkdir(parents=True, exist_ok=True)
    configuration = {
        'model': {'default': MODEL, 'provider': 'custom', 'api_mode': 'chat_completions',
                  'api_key': 'sandbox-bridge', 'base_url': model_url},
        'tools': {'tool_search': {'enabled': 'off'}}, 'agent': {'max_turns': 10},
        'auxiliary': {'title_generation': {'enabled': False}},
        'memory': {'memory_enabled': False, 'user_profile_enabled': False},
        'telemetry': {'enabled': False}, 'plugins': {'enabled': []},
    }
    (hermes_home / 'config.yaml').write_text(yaml.safe_dump(configuration))
    from run_agent import AIAgent
    from model_tools import get_tool_definitions

    import toolsets

    registered = register()
    definitions = get_tool_definitions(enabled_toolsets=[TOOLSET], quiet_mode=True)
    assert {item['function']['name'] for item in definitions} == registered
    write_json(OUT / 'tool-schemas.json', definitions)
    results = []
    print('PREFLIGHT PASS; starting live sessions', flush=True)
    try:
        for case in json.loads(STAGES.read_text()):
            history = list(case.get('seed_history', []))
            for index, stage in enumerate(case['stages'], 1):
                label = f"{case['id']}-{index}"
                folder = OUT / label
                folder.mkdir()
                available = set(registered)
                if stage.get('contract'):
                    if not stage['actions']:
                        available.discard('apply_action')
                    if not stage.get('expressions'):
                        available.discard('check_expression')
                stage_toolset = TOOLSET
                if available != registered:
                    suffix = ('actions' if 'apply_action' in available else
                              'verify' if 'check_expression' in available else 'read_only')
                    stage_toolset = TOOLSET + '_' + suffix
                    toolsets.TOOLSETS[stage_toolset] = {
                        'description': 'Stage-specific synthetic workflow tools',
                        'tools': sorted(available), 'includes': [],
                    }
                actual = get_tool_definitions(enabled_toolsets=[stage_toolset], quiet_mode=True)
                assert {tool['function']['name'] for tool in actual} == available
                write_json(folder / 'tool-schemas.json', actual)
                prompt = RULES + '\n\n' + stage['task']
                if stage.get('contract'):
                    skill = SKILL.read_text().split('---', 2)[-1].strip()
                    actions = ', '.join(stage['actions']) or 'none (read-only stage)'
                    prompt = skill + '\n\nAllowed actions: ' + actions + '\n\n' + stage['task']
                (folder / 'prompt.txt').write_text(prompt)
                ACTIVE = Broker(stage, history, folder / 'tool-ledger.jsonl')
                print('START', label, flush=True)
                agent = None
                started = time.monotonic()
                try:
                    agent = AIAgent(
                        base_url=model_url, api_key='sandbox-bridge', model=MODEL,
                        provider='custom', requested_provider='custom', api_mode='chat_completions',
                        enabled_toolsets=[stage_toolset], max_iterations=10, quiet_mode=True,
                        skip_context_files=True, load_soul_identity=False, skip_memory=True,
                        skip_background_review=True, fallback_model=None,
                    )
                    agent.suppress_status_output = True
                    raw = agent.run_conversation(prompt)
                    write_json(folder / 'model-result.json', raw)
                    row = grade(stage, ACTIVE, raw)
                except Exception as error:
                    row = {'pass': False, 'infrastructure_error': repr(error)}
                finally:
                    if agent is not None:
                        agent.close()
                history.extend(ACTIVE.committed)
                row.update(case=case['id'], stage=index, elapsed_seconds=round(time.monotonic()-started, 2))
                write_json(folder / 'grade.json', row)
                results.append(row)
                write_json(OUT / 'progress.json', results)
                print('RESULT', label, 'PASS' if row['pass'] else 'FAIL',
                      [k for k, ok in row.get('checks', {}).items() if not ok],
                      row.get('infrastructure_error', ''), flush=True)
    finally:
        server.shutdown()
        server.server_close()
    case_pass = {case['id']: all(row['pass'] for row in results if row['case'] == case['id'])
                 for case in json.loads(STAGES.read_text())}
    write_json(OUT / 'summary.json', {'model': MODEL, 'cases': case_pass, 'stages': results})
    print('DONE', sum(case_pass.values()), '/', len(case_pass), 'cases', flush=True)


if __name__ == '__main__':
    if sys.argv[1:] == ['--preflight']:
        preflight()
    else:
        run()
