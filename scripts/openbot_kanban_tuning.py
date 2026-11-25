"""Replay a fixed, paired holdout with and without verification instructions."""

from collections import Counter
import json
from pathlib import Path
from random import Random

from hermes_sandbox_worker import write_json
from run_suite import ROOT, iso

BOARD = ROOT / 'runs/kanban-200/round-01'
OPENBOT = ROOT / 'runs/openbot-replay/minicpm5-15b'
OUT = OPENBOT / 'kanban-verification'
HOLDOUT_START = 101
ARMS = ('control', 'verification')


def load(path):
    return json.loads(path.read_text())


def make_plan(cards):
    """Select two cards per task type without consulting any grades."""
    kinds = sorted({card['kind'] for card in cards})
    rng = Random(20261125)
    rows = []
    for index, kind in enumerate(kinds):
        choices = [card for card in cards if card['kind'] == kind
                   and int(card['id'][1:]) >= HOLDOUT_START]
        seeded = [card for card in choices if card['seed_history']]
        unseeded = [card for card in choices if not card['seed_history']]
        if seeded and unseeded:
            selected = [rng.choice(seeded), rng.choice(unseeded)]
        else:
            selected = rng.sample(choices, 2)
        rng.shuffle(selected)
        for offset, card in enumerate(selected):
            rows.append({'id': card['id'], 'kind': kind, 'seeded': bool(card['seed_history']),
                         'order': list(ARMS if (index + offset) % 2 == 0 else reversed(ARMS))})
    return rows


def usable(folder, outcome, infrastructure_failure):
    if not outcome or infrastructure_failure(folder):
        return False
    trace = folder / 'api-transcript.jsonl'
    return trace.is_file() and any(
        json.loads(line).get('http_status') == 200 for line in trace.open()
    )


def trial(card, arm, episode, infrastructure_failure):
    label = card['id'] + '-1'
    location = OUT / arm / label
    grade = location / 'grade.json'
    if grade.exists() and usable(location, load(grade), infrastructure_failure):
        return load(grade)
    if location.exists():
        attempts = OUT / 'infrastructure-attempts' / arm
        attempts.mkdir(parents=True, exist_ok=True)
        count = len(list(attempts.glob(label + '-*')))
        if count >= 3:
            raise RuntimeError(f'Infrastructure retry limit reached for {arm} {label}')
        location.rename(attempts / f'{label}-{count + 1}')
    prompt = (OPENBOT / 'kanban-200' / label / 'prompt.txt').read_text()
    if arm == 'verification':
        prompt += '\n\n' + (OUT / 'verification-instructions.txt').read_text()
    assert len(card['stages']) == 1
    print('START kanban-verification', arm, label, iso(), flush=True)
    result = episode(card['stages'][0], card['seed_history'], location.relative_to(OPENBOT), prompt)
    if not usable(location, result, infrastructure_failure):
        raise RuntimeError(f'No usable provider result for {arm} {label}')
    print('RESULT kanban-verification', arm, label, result['pass'], flush=True)
    return result


def results_for(ids, arm, infrastructure_failure):
    results = {}
    for card_id in ids:
        location = OUT / arm / (card_id + '-1')
        grade = location / 'grade.json'
        if grade.is_file():
            outcome = load(grade)
            if usable(location, outcome, infrastructure_failure):
                results[card_id] = outcome
    return results


def markdown_table(out):
    lines = ['| Card | Task | Preloaded history | Hermes | OpenBot control | OpenBot with guide |',
             '|---|---|---|---|---|---|']
    display = {True: 'Pass', False: 'Fail', None: 'Pending'}
    for row in out:
        lines.append(f"| {row['id']} | {row['kind']} | {'Yes' if row['seeded'] else 'No'} | "
                     f"{display[row['hermes']]} | {display[row['control']]} | {display[row['verification']]} |")
    return lines


def report(plan, cards, infrastructure_failure):
    hermes = {c['id']: c['lane'] == 'Done' for c in load(BOARD / 'board.json')['cards']}
    ids = [row['id'] for row in plan]
    seeded_ids = [c['id'] for c in cards if c['seed_history']]
    control = results_for(set(ids) | set(seeded_ids), 'control', infrastructure_failure)
    tuned = results_for(ids, 'verification', infrastructure_failure)
    rows = [dict(row, hermes=hermes[row['id']],
                 control=control.get(row['id'], {}).get('pass'),
                 verification=tuned.get(row['id'], {}).get('pass')) for row in plan]
    paired = [r for r in rows if r['control'] is not None and r['verification'] is not None]
    recovered = sum(not r['control'] and r['verification'] for r in paired)
    regressed = sum(r['control'] and not r['verification'] for r in paired)
    counts = Counter({arm: sum(r[arm] for r in paired) for arm in (*ARMS, 'hermes')})
    seeded = [control[card_id] for card_id in seeded_ids if card_id in control]
    status = {'planned_pairs': len(plan), 'completed_pairs': len(paired), 'passes': dict(counts),
              'recovered': recovered, 'regressed': regressed, 'seeded_baseline_completed': len(seeded),
              'seeded_baseline_total': len(seeded_ids), 'seeded_baseline_passed': sum(r['pass'] for r in seeded),
              'rows': rows}
    write_json(OUT / 'summary.json', status)
    n = len(paired)
    lines = [
        '# OpenBot Kanban verification holdout', '',
        f'{n} of {len(plan)} pairs completed. Results use the same model and independent grader.', '',
        '| Run | Passes on completed pairs |', '|---|---:|',
        f"| Archived Hermes | {counts['hermes']}/{n} |",
        f"| OpenBot, original instructions | {counts['control']}/{n} |",
        f"| OpenBot, verification guide | {counts['verification']}/{n} |", '',
        f'{recovered} cards changed from fail to pass. {regressed} changed from pass to fail.', '',
        f'Corrected seeded board control: {sum(r["pass"] for r in seeded)} passes on '
        f'{len(seeded)} of {len(seeded_ids)} affected cards replayed.', '',
        *markdown_table(rows), '',
        '[Protocol and training evidence](PROTOCOL.md) · [Verification instructions](verification-instructions.txt)', '',
    ]
    target = OUT / 'REPORT.md'
    temp = target.with_suffix('.tmp')
    temp.write_text('\n'.join(lines))
    temp.replace(target)
    return status


def run(episode, infrastructure_failure, publish, *, full_baseline=False):
    cards = load(BOARD / 'cards.json')
    by_id = {c['id']: c for c in cards}
    computed = make_plan(cards)
    plan_path = OUT / 'holdout.json'
    if not plan_path.is_file():
        raise RuntimeError('Freeze the holdout plan before running either arm.')
    plan = load(plan_path)
    if plan != computed:
        raise RuntimeError('Frozen holdout plan does not match the prespecified split.')
    report(plan, cards, infrastructure_failure)
    if full_baseline:
        work = [(c, ('control',)) for c in cards if c['seed_history']]
    else:
        work = [(by_id[r['id']], r['order']) for r in plan]
    try:
        for index, (card, arms) in enumerate(work, 1):
            for arm in arms:
                trial(card, arm, episode, infrastructure_failure)
                report(plan, cards, infrastructure_failure)
            if index % 5 == 0:
                publish()
    finally:
        publish()


if __name__ == '__main__':
    path = OUT / 'holdout.json'
    if path.exists():
        raise SystemExit('Holdout plan already exists.')
    write_json(path, make_plan(load(BOARD / 'cards.json')))
