"""Pair live OpenBot replay scores with the archived same-model Hermes scores."""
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
            if key not in archived or not replayed.get('provider_requests') or (replay/key/'infrastructure-error.json').exists():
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
        replay=read(OUT/name/'summary.json',{})
        p=f"{replay['passed']}/{replay['total']}" if replay else 'Pending'
        lines.append(f"| {name} | {p} | {original['passed']}/{original['total']} |")
    baseline=read(ROOT/'runs/kanban-200/round-01/board.json',{})['cards']
    board=grades(OUT/'kanban-200')
    outcomes=[]
    for card in baseline:
        if (row:=board.get(card['id']+'-1')) and row.get('provider_requests') and not (
            OUT/'kanban-200'/(card['id']+'-1')/'infrastructure-error.json'
        ).exists():
            outcomes.append({'id':card['id'],'kind':card['kind'],'openbot_pass':row['pass'],
                             'hermes_pass':card['lane']=='Done',
                             'openbot_outcome':(row.get('submission_check') or {}).get('status')})
    lines.extend(['', '## 200-card board', '',
                  f"{len(outcomes)}/200 cards paired. On these cards OpenBot passed "
                  f"{sum(r['openbot_pass'] for r in outcomes)} and Hermes passed "
                  f"{sum(r['hermes_pass'] for r in outcomes)}.", ''])
    progress={'updated':iso(),'workflow_pairs':paired,'board_pairs':outcomes}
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
