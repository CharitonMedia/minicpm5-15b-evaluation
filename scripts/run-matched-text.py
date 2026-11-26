"""Replay one matched text benchmark case at a time through Hermes and OpenBot."""

import argparse
import fcntl
from importlib import import_module
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import time

from hermes_sandbox_worker import write_json
from run_hermes_sandbox import Bridge, InferenceBridge, isolated_command
from run_suite import ROOT, iso, redact
from text_followup_report import update

openbot = import_module('run-openbot-replay')
fixture = import_module('openbot-fixture-service')
OUT = openbot.RESULTS / 'text-followup-20261125'
ARCHIVE = ROOT / 'runs/adaptive-office/c16-invoice-heldout'
BASE_PROMPT = json.loads((ARCHIVE / 'prompts.json').read_text())[0].replace(str(ARCHIVE/'work'), '/work')
OFFICE_RULE = 'For missing_fields, list the exact header name of every blank cell on each retained input row.'


class HermesBridge(Bridge):
    def do_POST(self):
        if self.path in ('/tools/call', '/tools/probe'):
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 262144:
                    raise ValueError('Invalid tool request size')
                payload = json.loads(self.rfile.read(size))
                if payload['name'] not in self.server.schemas:
                    raise ValueError('Tool not part of this benchmark case')
                with self.server.tool_lock:
                    value = ({'benchmark_probe': True} if self.path == '/tools/probe' else
                             self.server.dispatch(payload['name'], payload['arguments']))
                    if isinstance(value, str):
                        value = json.loads(value)
                data = json.dumps(value).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except (OSError, ValueError, KeyError, TypeError) as error:
                self.send_error(400, redact(str(error)))
            return
        if self.server.calls >= self.server.budget:
            self.send_error(429, 'Benchmark model request allowance reached')
            return
        super().do_POST()


def run_hermes(out, prompt, state, schemas, budget, seconds):
    out.mkdir(parents=True, exist_ok=True)
    (out/'prompt.txt').write_text(prompt)
    start = time.monotonic()
    result = {}
    with tempfile.TemporaryDirectory(prefix='hermes-text-') as folder:
        wiring = Path(folder)
        skill = wiring/'skill.md'
        skill.touch()
        cases = wiring/'cases.json'
        cases.write_text('[]')
        settings = wiring/'matched.json'
        write_json(settings, {'tools': schemas, 'budget': budget})
        with InferenceBridge(str(wiring/'model.sock'), HermesBridge) as server:
            server.out, server.calls, server.guard = out, 0, threading.Lock()
            server.schemas, server.budget, server.tool_lock = schemas, budget, threading.RLock()
            server.dispatch = state.broker.dispatch
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                command = isolated_command(out, wiring)
                command[command.index('/lab/worker.py')-1] = str(ROOT/'scripts/hermes_matched_worker.py')
                for path in (skill, cases):
                    command[command.index('/lab/'+path.name)-1] = str(path)
                where = command.index('/lab')+1
                command[where:where] = ['--ro-bind', str(ROOT/'scripts/hermes_sandbox_worker.py'),
                                        '/lab/base_worker.py', '--ro-bind', str(settings), '/lab/matched.json']
                with (out/'worker.log').open('w') as log:
                    process = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                             timeout=seconds, check=False)
                if process.returncode:
                    raise RuntimeError(f'Hermes worker exited {process.returncode}; see {out}/worker.log')
                result = json.loads((out/'hermes-result.json').read_text())
            except subprocess.TimeoutExpired:
                result = {'completed': False, 'failed': True, 'error': 'Hermes turn deadline reached'}
            finally:
                server.shutdown()
    grade = state.finish(result.get('completed') is True and not result.get('failed'),
                         not result.get('completed') or bool(result.get('failed')))
    grade['provider_requests'] = server.calls
    grade['elapsed_seconds'] = round(time.monotonic()-start, 2)
    openbot.record(out/'grade.json', grade)
    return grade


def run_arm(case, harness, prompt, *, stage=None, spec=None, phase=None, budget=40, seconds=900,
            results_root=OUT):
    relative = results_root.relative_to(openbot.RESULTS)/case/harness
    if phase is not None:
        relative /= f'phase-{phase}'
    out = openbot.RESULTS/relative
    if (out/'grade.json').exists():
        return json.loads((out/'grade.json').read_text())
    print('START', case, harness, phase or '', iso(), flush=True)
    if harness == 'openbot':
        grade = openbot.episode(stage, [], relative, prompt, phase=phase, special=spec, seconds=seconds)
    else:
        params = {'stage': stage, 'history': [], 'path': str(relative)}
        params.update(spec or {})
        if phase is not None:
            params['phase'] = phase
        state = fixture.Benchmark()
        state.activate(params)
        schemas = {name: schema for name, schema in fixture.ALL_SCHEMAS.items()
                   if name in state.permitted()}
        grade = run_hermes(out, prompt, state, schemas, budget, seconds)
    print('RESULT', case, harness, phase or '', json.dumps(
        {k: v for k, v in grade.items() if k in ('pass', 'completed', 'failed', 'provider_requests', 'elapsed_seconds')}
    ), flush=True)
    return grade


def office(case, clarified=False, archive=ARCHIVE):
    prompt = BASE_PROMPT + ('\n'+OFFICE_RULE+'\n' if clarified else '')
    spec = {'special': 'office', 'archive': str(archive.relative_to(ROOT)), 'condition': 'invoice-heldout',
            'skills_archive': ARCHIVE.name}
    for harness in ('hermes', 'openbot'):
        run_arm(case, harness, prompt, spec=spec)


def publish():
    subprocess.run(['bash', str(ROOT/'scripts/push-private.sh')], cwd=ROOT, check=True, timeout=150)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=['office-baseline','office-clarified','office-transfer',
                                         'packet','diagnosis','regression','handoff'])
    args = parser.parse_args()
    with (openbot.RUNTIME/'campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.case == 'office-baseline':
            office(args.case)
        elif args.case == 'office-clarified':
            office(args.case, clarified=True)
        else:
            from matched_text_cases import run_case
            run_case(args.case, run_arm, office, OUT)
        update()
        publish()


if __name__ == '__main__':
    main()
