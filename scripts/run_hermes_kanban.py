"""Run a resumable serial Kanban queue using the existing Hermes sandbox."""

from collections import Counter
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'fixtures/hermes-sandbox/kanban-200.json'
BOARD = ROOT / 'runs/kanban-200/round-01'
CHUNK = 10
LANES = ('In progress', 'Ready', 'Done', 'Needs review', 'Blocked')


def write(path, data):
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(data)
    tmp.replace(path)


def save(path, value):
    write(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def load(path):
    return json.loads(path.read_text())


def completed():
    return {p.parent.name[:-2]: (load(p), p.relative_to(BOARD).as_posix())
            for p in sorted((BOARD / 'batches').glob('*/K???-1/grade.json'))}


def state(cards, active=None, blocked=None, message=None):
    progress = completed()
    rows = []
    for card in cards:
        key = card['id']
        row = {field: card[field] for field in ('id', 'kind', 'title')}
        if key in progress:
            grade, path = progress[key]
            row.update(lane='Done' if grade['pass'] else 'Needs review', grade=path,
                       outcome=grade.get('submission_check', {}).get('status', 'infrastructure_error'),
                       seconds=grade['elapsed_seconds'],
                       failed_checks=[k for k, v in grade.get('checks', {}).items() if not v])
        else:
            row['lane'] = 'Blocked' if key == blocked else 'In progress' if key == active else 'Ready'
        rows.append(row)
    lanes = Counter(row['lane'] for row in rows)
    outcomes = Counter(row['outcome'] for row in rows if 'outcome' in row)
    counts = {name: lanes[name] for name in LANES}
    save(BOARD / 'board.json', {'total': len(rows), 'lanes': counts, 'outcomes': dict(outcomes),
                                'message': message, 'cards': rows})
    clock = datetime.now(timezone.utc).isoformat(timespec='seconds')
    lines = ['# MiniCPM 200-task Kanban board', '',
             f'Updated {clock}. Hermes runs one card at a time.', '',
             '| ' + ' | '.join(LANES) + ' |', '| ' + ' | '.join(['---:'] * len(LANES)) + ' |',
             '| ' + ' | '.join(str(counts[name]) for name in LANES) + ' |', '']
    if message:
        lines.extend([message, ''])
    lines.extend(['| Submission outcome | Cards |', '| --- | ---: |'])
    for key, label in (('first_pass', 'Passed on the first submission'),
                       ('recovered', 'Passed after rejection feedback'),
                       ('accepted_failed_grading', 'Accepted submission failed independent grading'),
                       ('unresolved', 'No accepted result'), ('infrastructure_error', 'Runner error')):
        lines.append(f'| {label} | {outcomes[key]} |')
    lines.extend(['', '| Task type | Done | Needs review | Remaining |',
                  '| --- | ---: | ---: | ---: |'])
    for kind in dict.fromkeys(row['kind'] for row in rows):
        by_lane = Counter(row['lane'] for row in rows if row['kind'] == kind)
        label = kind.replace('-', ' ')
        remaining = by_lane['Ready'] + by_lane['In progress'] + by_lane['Blocked']
        lines.append(f"| {label} | {by_lane['Done']} | {by_lane['Needs review']} | {remaining} |")
    lines.extend(['', '[Protocol](../../../protocol/HERMES-KANBAN-200.md) · [Card fixtures](cards.json)'])
    for lane in LANES:
        lines.extend(['', f'## {lane} ({counts[lane]})', ''])
        for row in rows:
            if row['lane'] != lane:
                continue
            label = f"{row['id']} · {row['title']}"
            if 'grade' in row:
                label = f"[{label}]({row['grade']}) · {row['seconds']:.1f} s"
                if row['failed_checks']:
                    label += " · " + ', '.join(row['failed_checks'])
            lines.append('- ' + label)
    write(BOARD / 'BOARD.md', '\n'.join(lines) + '\n')


def publish():
    try:
        sync = subprocess.run(['bash', str(ROOT / 'scripts/push-private.sh')], cwd=ROOT,
                              check=False, timeout=90)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f'Private sync error: {error}', flush=True)
        return False
    return sync.returncode == 0


def active_card(folder):
    for p in sorted(folder.glob('K???-1/prompt.txt')):
        if not (p.parent / 'grade.json').exists():
            return p.parent.name[:-2]
    return None


def run_batch(todo, index, attempt, cards):
    label = f'{index:02d}-{attempt:02d}'
    out = BOARD / 'batches' / label
    files = BOARD / 'batch-inputs'
    files.mkdir(exist_ok=True)
    batch_file = files / f'{label}.json'
    save(batch_file, todo)
    command = [sys.executable, str(ROOT / 'scripts/run_hermes_sandbox.py'), '--fixture', str(batch_file),
               '--output', str(out), '--no-push']
    first_card = todo[0]['id']
    state(cards, active=first_card)
    runner = subprocess.Popen(command, cwd=ROOT)
    trace = out / 'api-transcript.jsonl'
    last = (first_card, 0)
    offset = 0
    rate_limits = 0
    pause = None
    try:
        while runner.poll() is None:
            time.sleep(4)
            active = active_card(out)
            count = len(completed())
            if (active, count) != last:
                state(cards, active=active)
                last = active, count
            if trace.exists():
                with trace.open('rb') as source:
                    source.seek(offset)
                    for line in source:
                        if not line.endswith(b'\n'):
                            break
                        offset += len(line)
                        code = json.loads(line)['http_status']
                        if code in (401, 402, 403):
                            pause = f'Provider rejected the configured key or route with HTTP {code}.'
                            break
                        rate_limits = rate_limits + 1 if code == 429 else 0
                        if rate_limits >= 3:
                            pause = 'Provider returned three consecutive HTTP 429 responses.'
                            break
                if pause:
                    break
    finally:
        if runner.poll() is None:
            runner.terminate()
            try:
                runner.wait(timeout=20)
            except subprocess.TimeoutExpired:
                runner.kill()
                runner.wait()
    print(f'BATCH {label} exit {runner.returncode}, {len(completed())}/{len(cards)} graded', flush=True)
    return runner.returncode, pause


def main():
    BOARD.mkdir(parents=True, exist_ok=True)
    (BOARD / 'batches').mkdir(exist_ok=True)
    snapshot = BOARD / 'cards.json'
    if not snapshot.exists():
        shutil.copy2(FIXTURE, snapshot)
    cards = load(snapshot)
    assert [card['id'] for card in cards] == [f'K{n:03d}' for n in range(1, 201)]
    state(cards)
    if not publish():
        print('Initial private publication failed. The board is available on LawLab.', flush=True)
    for index, start in enumerate(range(0, len(cards), CHUNK), 1):
        group = cards[start:start + CHUNK]
        for retry in range(1, 4):
            previous = completed()
            todo = [card for card in group if card['id'] not in previous]
            if not todo:
                break
            labels = [int(path.name.split('-')[1]) for path in (BOARD / 'batches').glob(f'{index:02d}-*')]
            attempt = max(labels, default=0) + 1
            code, pause = run_batch(todo, index, attempt, cards)
            remaining = [card['id'] for card in group if card['id'] not in completed()]
            if code == 0 and not remaining:
                state(cards)
                if not publish():
                    print('Private checkpoint push failed. The next checkpoint includes these logs.', flush=True)
                break
            issue = pause or f'Sandbox batch exited with status {code}.'
            if pause and 'HTTP 429' in pause and retry < 3:
                state(cards, blocked=remaining[0] if remaining else None, message=issue + ' Retrying after 60 seconds.')
                time.sleep(60)
                continue
            if not pause and retry < 3 and remaining:
                state(cards, blocked=remaining[0], message=issue + ' Restarting the unfinished cards.')
                continue
            state(cards, blocked=remaining[0] if remaining else None, message=issue)
            publish()
            return 1
    expected = len(cards)
    actual = len(completed())
    assert actual == expected, (actual, expected)
    state(cards, message=f'All {actual} cards have recorded outcomes.')
    return 0 if publish() else 2


if __name__ == '__main__':
    with (ROOT / 'runtime/kanban-200.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sys.exit(main())
