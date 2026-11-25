"""Checkpoint replay results in the existing private evidence repository."""
import json
from pathlib import Path
import subprocess
import sys
import time

from prepare_cross_model import ROOT, EVIDENCE
from run_cross_model import plan

EXPECTED = {job['label'] for job in plan()}
PROGRESS = EVIDENCE / 'status.json'
BOARD = EVIDENCE / 'kanban-200/round-01/board.json'
LOG = ROOT / 'runtime/cross-model/publication.log'


def load(path):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return {}


def publish():
    subprocess.run([sys.executable, 'scripts/cross_model_report.py'], cwd=ROOT, check=True)
    try:
        with LOG.open('a') as log:
            return subprocess.run(['bash', 'scripts/push-private.sh'], cwd=ROOT, stdout=log,
                                  stderr=subprocess.STDOUT, timeout=120).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def main():
    checkpoint = None
    while True:
        progress, board = load(PROGRESS), load(BOARD)
        finished = progress.get('finished', [])
        outcomes = board.get('outcomes', {})
        recorded = sum(outcomes.values())
        done = progress.get('campaign_exited') and EXPECTED <= {job['label'] for job in finished}
        point = (len(finished), recorded // 10, bool(done))
        if point != checkpoint:
            if publish():
                checkpoint = point
                print('PRIVATE CHECKPOINT', point, flush=True)
                if done:
                    return
            else:
                print('PRIVATE CHECKPOINT RETRY', point, flush=True)
        time.sleep(30)


if __name__ == '__main__':
    main()
