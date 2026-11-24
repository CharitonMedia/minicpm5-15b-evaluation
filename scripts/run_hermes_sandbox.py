"""Launch an isolated sandbox with a single credential-bearing inference bridge."""
import argparse
import fcntl
import json
from pathlib import Path
import shutil
import socketserver
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler
import urllib.request
import urllib.error

from run_suite import KEY, MODEL, ROOT, dump, iso, redact

SOCKET_TIMEOUT = 90
REQUEST_BUDGET = 140
WORKER = ROOT / 'scripts/hermes_sandbox_worker.py'
FIXTURE = ROOT / 'fixtures/hermes-sandbox/cases.json'
PYTHON = '/usr/local/lib/hermes-agent/venv/bin/python'
SKILL = ROOT / 'fixtures/hermes-sandbox/workflow-skill/SKILL.md'
CONTRACT = ROOT / 'scripts/hermes_workflow_contract.py'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Bridge(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path != '/v1/chat/completions':
            self.send_error(404)
            return
        size = int(self.headers.get('Content-Length', '0'))
        if not 0 < size <= 524288:
            self.send_error(413)
            return
        try:
            body = self.rfile.read(size)
            payload = json.loads(body)
        except ValueError:
            self.send_error(400)
            return
        if not isinstance(payload, dict) or payload.get('model') != MODEL:
            self.send_error(403)
            return
        with self.server.guard:
            if self.server.calls >= REQUEST_BUDGET:
                self.send_error(429)
                return
            self.server.calls += 1
        request = urllib.request.Request(
            'https://api.modelbest.cn/v1/chat/completions', data=body,
            headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'},
            method='POST',
        )
        started = time.monotonic()
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=SOCKET_TIMEOUT) as response:
                status, content_type, data = response.status, response.headers['Content-Type'], response.read()
        except urllib.error.HTTPError as error:
            status, content_type, data = error.code, 'application/json', error.read()
        except OSError:
            status, content_type, data = 502, 'application/json', b'{"error":{"message":"preview API transport failed"}}'
        with self.server.guard, (self.server.out / 'api-transcript.jsonl').open('a') as sink:
            entry = {'at': iso(), 'elapsed_seconds': round(time.monotonic() - started, 3),
                     'http_status': status, 'request': payload, 'response': data.decode(errors='replace')}
            sink.write(redact(json.dumps(entry, ensure_ascii=False)) + '\n')
        self.send_response(status)
        self.send_header('Content-Type', content_type or 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except BrokenPipeError:
            pass


class InferenceBridge(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


def isolated_command(out, socket_dir, preflight=False):
    command = ['sudo', '-n', '/usr/bin/bwrap', '--unshare-net', '--unshare-pid', '--unshare-ipc', '--unshare-uts', '--die-with-parent',
               '--new-session', '--clearenv',
               '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin',
               '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
               '--proc', '/proc', '--dev', '/dev', '--perms', '1777', '--tmpfs', '/tmp', '--dir', '/etc',
               '--ro-bind', '/etc/localtime', '/etc/localtime', '--dir', '/lab',
               '--ro-bind', str(WORKER), '/lab/worker.py',
               '--ro-bind', str(out / 'skill.md'), '/lab/skill.md',
               '--ro-bind', str(CONTRACT), '/lab/hermes_workflow_contract.py',
               '--ro-bind', str(out / 'cases.json'), '/lab/cases.json',
               '--bind', str(out), '/out', '--ro-bind', str(socket_dir), '/bridge',
               '--chdir', '/out', '--setenv', 'PATH', '/usr/bin:/bin',
               '--setenv', 'HOME', '/tmp', '--setenv', 'HERMES_HOME', '/tmp/hermes',
               '--setenv', 'PYTHONUNBUFFERED', '1', '--', '/usr/bin/setpriv',
               '--reuid=1000', '--regid=1000', '--clear-groups', '--no-new-privs',
               PYTHON, '/lab/worker.py']
    if preflight:
        command.append('--preflight')
    return command


def run(fixture, out=None, publish=True):
    stamp = iso().replace('-', '').replace(':', '').split('.')[0] + 'Z'
    out = out or ROOT / 'runs/sandbox-workflows' / stamp
    out.mkdir(parents=True)
    shutil.copy2(fixture, out / 'cases.json')
    shutil.copy2(SKILL, out / 'skill.md')
    dump(out / 'manifest.json', {'started_utc': iso(), 'model': MODEL,
         'case_order': [case['id'] for case in json.loads((out / 'cases.json').read_text())],
         'isolation': 'bwrap mount, PID and network namespaces; dropped privileges; synthetic tools',
         'only_upstream': 'https://api.modelbest.cn/v1/chat/completions',
         'request_budget': REQUEST_BUDGET, 'wall_timeout_seconds': 1500})
    print('RUN', out, flush=True)
    with tempfile.TemporaryDirectory(prefix='hermes-fixture-') as tmp:
        directory = Path(tmp)
        with InferenceBridge(str(directory / 'model.sock'), Bridge) as bridge:
            bridge.out, bridge.calls, bridge.guard = out, 0, threading.Lock()
            threading.Thread(target=bridge.serve_forever, daemon=True).start()
            try:
                subprocess.run(isolated_command(out, directory, preflight=True),
                               timeout=20, check=True)
                subprocess.run(isolated_command(out, directory), timeout=1500, check=True)
            finally:
                bridge.shutdown()
                dump(out / 'bridge-summary.json', {'forwarded_requests': bridge.calls, 'finished_utc': iso()})
    if publish:
        subprocess.run(['bash', str(ROOT / 'scripts/push-private.sh')], cwd=ROOT, timeout=60, check=True)
        print('Evidence pushed to private repository.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture', type=Path, default=FIXTURE)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--no-push', action='store_true')
    args = parser.parse_args()
    with (ROOT / 'runtime/adaptive-campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(args.fixture, args.output, publish=not args.no_push)
