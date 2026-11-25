"""Pair live OpenBot replay scores with the archived same-model Hermes scores."""
from collections import Counter
import json
from pathlib import Path

from prepare_cross_model import SANDBOX
from run_suite import ROOT, iso

OUT=ROOT/'runs/openbot-replay/minicpm5-15b'
RUNTIME=ROOT/'runtime/openbot-replay'


def read(path, default):
    return json.loads(path.read_text()) if path.is_file() else default


def grades(in_dir):
    return {path.parent.name:read(path,{}) for path in in_dir.glob('*/grade.json')}


def scored(folder,grade):
    if not grade.get('provider_requests') or (folder/'infrastructure-error.json').is_file():
        return False
    result=read(folder/'task-result.json',{})
    error=str(result.get('error') or '')
    if any(x in error for x in ('fixture_service_error','OpenBot did not expose','OpenBot did not send','401:', '402:')):
        return False
    trace=folder/'api-transcript.jsonl'
    return trace.is_file() and any(json.loads(line).get('http_status')==200 for line in trace.open())


def change_report():
    lines=['# MiniCPM 15B through OpenBot and Hermes', '',
           'Private benchmark. Both runs use MiniCPM5-15B-A2.5B at ModelBest. OpenBot uses Pi; see [methodology](METHODS.md).','',
           '| Workflow variant | OpenBot cases | Hermes cases | OpenBot stages so far | Hermes on same stages |',
           '|---|---:|---:|---:|---:|']
    paired={}
    for label,stamp in SANDBOX.items():
        base=ROOT/'runs/sandbox-workflows'/stamp
        replay=OUT/label
        original=read(base/'summary.json',{})['cases']
        done=read(replay/'summary.json',{}).get('cases')
        archived=grades(base)
        new=grades(replay)
        valid=[]
        for key,replayed in new.items():
            if key not in archived or not scored(replay/key,replayed):
                continue
            if (base/key/'prompt.txt').read_bytes()!=(replay/key/'prompt.txt').read_bytes():
                continue
            valid.append({'stage':key,'openbot_pass':replayed['pass'],'hermes_pass':archived[key]['pass']})
        paired[label]=valid
        archive_count=f'{sum(original.values())}/{len(original)}'
        task_count=f'{sum(done.values())}/{len(done)}' if done and len(valid)==len(new) else 'Pending'
        p=f"{sum(v['openbot_pass'] for v in valid)}/{len(valid)}" if valid else 'Pending'
        b=f"{sum(v['hermes_pass'] for v in valid)}/{len(valid)}" if valid else 'Pending'
        lines.append(f'| {label} | {task_count} | {archive_count} | {p} | {b} |')
    lines += ['', '## Linked Kanban', '',
              '| Variant | OpenBot checks | Hermes checks |', '|---|---:|---:|']
    for name,stamp in (
        ('linked-kanban-original','linked-kanban-20261125T143417Z'),
        ('linked-kanban-clarified','linked-kanban-clarified-20261125T144220Z'),
    ):
        original=read(ROOT/'runs/live-research'/stamp/'summary.json',{})
        path=OUT/name
        limited=any('Benchmark waited 240 seconds' in file.read_text()
                    for file in path.glob('phase-*/task-result.json'))
        if limited:
            path=OUT/(name+'-matched-time')
        replay=read(path/'summary.json',{})
        p=f"{replay['passed']}/{replay['total']}" if replay else ('Matched timeout replay queued' if limited else 'Pending')
        lines.append(f"| {name} | {p} | {original['passed']}/{original['total']} |")
    baseline=read(ROOT/'runs/kanban-200/round-01/board.json',{})['cards']
    board=grades(OUT/'kanban-200')
    fixture_cards=read(ROOT/'runs/kanban-200/round-01/cards.json',[])
    seeded={card['id'] for card in fixture_cards if card['seed_history']}
    outcomes=[]
    for card in baseline:
        if (row:=board.get(card['id']+'-1')) and scored(OUT/'kanban-200'/(card['id']+'-1'),row):
            outcomes.append({'id':card['id'],'kind':card['kind'],'openbot_pass':row['pass'],
                             'hermes_pass':card['lane']=='Done',
                             'seeded':card['id'] in seeded,
                             'openbot_outcome':(row.get('submission_check') or {}).get('status')})
    lines.extend(['', '## 200-card board', '',
                  'The original OpenBot runner omitted starting action history on cards that supplied it. '
                  'The original totals are retained for audit. The rows show which comparison used matched inputs.', '',
                  '| Original run | Cards | OpenBot passes | Hermes passes |',
                  '|---|---:|---:|---:|'])
    for label, rows in (
        ('No starting history, matched', [r for r in outcomes if not r['seeded']]),
        ('Starting history, mismatched', [r for r in outcomes if r['seeded']]),
        ('Total, includes mismatched cards', outcomes),
    ):
        lines.append(f"| {label} | {len(rows)} | {sum(r['openbot_pass'] for r in rows)} | "
                     f"{sum(r['hermes_pass'] for r in rows)} |")
    tuning = read(OUT/'kanban-verification/summary.json', {})
    corrected = tuning.get('seeded_baseline_completed', 0)
    lines.extend(['', '[Verification tuning and corrected replay](kanban-verification/PROTOCOL.md).'])
    if tuning:
        lines.append(f"Corrected seeded control replay has {corrected}/{len(seeded)} grades. "
                     f"[Progress and holdout results](kanban-verification/REPORT.md).")
        if corrected == len(seeded):
            corrected_passes = (tuning['seeded_baseline_passed']
                                + sum(r['openbot_pass'] for r in outcomes if not r['seeded']))
            lines.append(f"Corrected OpenBot control: **{corrected_passes}/{len(outcomes)}**. "
                         f"Archived Hermes: **{sum(r['hermes_pass'] for r in outcomes)}/{len(outcomes)}**.")
    if outcomes:
        counts=Counter(row['openbot_outcome'] for row in outcomes)
        lines.extend(['', '| Original OpenBot outcome | Count |','|---|---:|'])
        for key in ('first_pass','recovered','accepted_failed_grading','unresolved'):
            lines.append(f"| {key.replace('_',' ')} | {counts[key]} |")
    lines.append('')
    cycles=read(ROOT/'protocol/adaptive-20261124/cycles.json',[])
    expanded=[]
    for item in cycles:
        if item['cycle']==12:
            continue
        name=f"adaptive-{item['cycle']:02d}-{item['condition']}"
        old=ROOT/item['run']
        new=read(OUT/'adaptive'/name/'grade.json',{})
        if item['kind']=='office':
            archive=read(old/'evaluation.json',{})
            key='objective_checks_pass'
        else:
            archive=read(old/'GRADE.json',{})
            key='supervisor_rules_pass'
        observed=new.get('independent_grade',{}).get(key)
        expanded.append({'id':name,'kind':item['kind'],'openbot_pass':observed,'hermes_pass':archive.get(key)})
    lines += ['## Office and supervision', '',
              '| Group | OpenBot paired passes | Hermes on the same runs |',
              '|---|---:|---:|']
    for family in ('office','supervision'):
        valid=[row for row in expanded if row['kind']==family
               and isinstance(row['hermes_pass'],bool) and isinstance(row['openbot_pass'],bool)]
        p=f"{sum(r['openbot_pass'] for r in valid)}/{len(valid)}" if valid else 'Pending'
        h=f"{sum(r['hermes_pass'] for r in valid)}/{len(valid)}" if valid else 'Pending'
        lines.append(f'| {family} | {p} | {h} |')
    legacy=[]
    for old in read(ROOT/'results-index.json',[]):
        new=read(OUT/'legacy'/old['run']/'grade.json',{})
        score=new.get('independent_grade',{}).get('automated_all_pass')
        if isinstance(score,bool):
            legacy.append({'id':old['run'],'openbot_pass':score,'hermes_pass':old['checks_pass']})
    if legacy:
        lines += ['', '## Earlier graded cases', '',
                  f"{len(legacy)}/11 paired. OpenBot passed {sum(r['openbot_pass'] for r in legacy)} "
                  f"and Hermes passed {sum(r['hermes_pass'] for r in legacy)}."]
    lines += ['', '## Odyssey', '']
    for mode in ('odyssey-one-shot','odyssey-repair'):
        item=read(OUT/mode/'summary.json',{})
        verdict=(item.get('browser',{}).get('passed') if mode=='odyssey-one-shot' else item.get('effective_pass'))
        if item:
            lines.append(f'- {mode} verified pass: {verdict}. [Evidence]({mode}/summary.json)')
        else:
            lines.append(f'- {mode} is queued.')
    lines.append('')
    progress={'updated':iso(),'workflow_pairs':paired,'board_pairs':outcomes,'adaptive_pairs':expanded,'legacy_pairs':legacy}
    return '\n'.join(lines),progress


def main():
    report,data=change_report()
    (OUT/'REPORT.md').write_text(report)
    out=OUT/'comparison.json'
    tmp=out.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,indent=2)+'\n')
    tmp.replace(out)


if __name__=='__main__':
    main()
