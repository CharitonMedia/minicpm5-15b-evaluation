"""Run a task agent with only its case, read-only skills, and an inference socket."""
import os
from pathlib import Path
import select
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
from contextlib import contextmanager


def relay(left, right):
    peers = {left: right, right: left}
    while peers:
        readable, _, _ = select.select(list(peers), [], [], 180)
        if not readable:
            return
        for source in readable:
            target = peers[source]
            data = source.recv(65536)
            if data:
                target.sendall(data)
            else:
                target.shutdown(socket.SHUT_WR)
                del peers[source]


class UnixToInference(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            with socket.create_connection(('127.0.0.1', self.server.port), timeout=5) as upstream:
                upstream.settimeout(185)
                relay(self.request, upstream)
        except OSError:
            pass


class InferenceToUnix(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            with socket.socket(socket.AF_UNIX) as upstream:
                upstream.connect('/inference/model.sock')
                relay(self.request, upstream)
        except OSError:
            pass


class UnixServer(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True


class LoopbackServer(socketserver.ThreadingTCPServer):
    daemon_threads = True


@contextmanager
def bridge(port):
    with tempfile.TemporaryDirectory(prefix='mini-replay-') as folder:
        directory = Path(folder)
        with UnixServer(str(directory / 'model.sock'), UnixToInference) as server:
            server.port = port
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                yield directory
            finally:
                server.shutdown()


def command(run, home, work, temp, socket_dir, worker, port, env):
    helper = Path(__file__).resolve()
    cmd = ['sudo', '-n', '/usr/bin/bwrap', '--unshare-net', '--unshare-pid',
           '--unshare-ipc', '--unshare-uts', '--die-with-parent', '--clearenv',
           '--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin',
           '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
           '--proc', '/proc', '--dev', '/dev', '--dir', '/etc',
           '--ro-bind', '/etc/localtime', '/etc/localtime',
           '--ro-bind-try', '/etc/fonts', '/etc/fonts',
           '--bind', str(run), str(run), '--bind', str(home), str(home),
           '--ro-bind', str(home / 'skills'), str(home / 'skills'),
           '--bind', str(temp), '/tmp', '--ro-bind', str(socket_dir), '/inference',
           '--ro-bind', str(helper), '/cross_model_sandbox.py',
           '--ro-bind', str(worker), '/worker.py', '--chdir', str(work)]
    parents = {parent for mounted in (run, home) for parent in mounted.parents if parent != Path('/')}
    for parent in sorted(parents, key=lambda path: len(path.parts)):
        cmd.extend(['--chmod', '0755', str(parent)])
    keys = ('HOME', 'HERMES_HOME', 'HERMES_YOLO_MODE', 'HERMES_ACCEPT_HOOKS',
            'PYTHONUNBUFFERED', 'BENCH_ROOT', 'BENCH_RUN', 'BENCH_CASE',
            'BENCH_PROXY', 'BENCH_MAX_TURNS', 'PATH')
    for key in keys:
        if key in env:
            cmd.extend(['--setenv', key, env[key]])
    return cmd + [
        '--', '/usr/bin/setpriv', '--reuid=' + str(os.getuid()),
        '--regid=' + str(os.getgid()), '--clear-groups', '--no-new-privs',
        sys.executable, '/cross_model_sandbox.py', str(port),
    ]


def main():
    with LoopbackServer(('127.0.0.1', int(sys.argv[1])), InferenceToUnix) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return subprocess.call([sys.executable, '/worker.py'])


if __name__ == '__main__':
    sys.exit(main())
