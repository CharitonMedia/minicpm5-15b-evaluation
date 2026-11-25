"""Replay recorded model-evaluation episodes on the local comparison model."""
import fcntl
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import time
import urllib.request

from prepare_cross_model import ROOT, REPLAY, EVIDENCE, LOCAL, TARGET, SANDBOX

PYTHON = '/usr/local/lib/hermes-agent/venv/bin/python'
STATUS = EVIDENCE/'status.json'


def now():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    return json.loads(path.read_text())


def write(path,data):
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(data,indent=2)+'\n')
    temp.replace(path)


def health():
    with urllib.request.urlopen(LOCAL+'/health',timeout=5) as response:
        return read_response(response).get('status') == 'ok'


def read_response(response):
    return json.loads(response.read())


def verify_local():
    with urllib.request.urlopen(LOCAL+'/v1/models',timeout=5) as response:
        models={d['id'] for d in read_response(response)['data']}
    assert TARGET in models, models
    path=EVIDENCE/'transport-smoke.json'
    if path.exists():
        return
    request={'model':TARGET,'messages':[{'role':'user','content':'Call check_value with value 17.'}],
             'tools':[{'type':'function','function':{'name':'check_value','description':'Check an integer.',
              'parameters':{'type':'object','properties':{'value':{'type':'integer'}},'required':['value']}}}],
             'temperature':0}
    resp=urllib.request.Request(LOCAL+'/v1/chat/completions',data=json.dumps(request).encode(),
         headers={'Content-Type':'application/json'},method='POST')
    with urllib.request.urlopen(resp,timeout=120) as response:
        r=read_response(response)
    message=r['choices'][0]['message']
    calls=message.get('tool_calls') or []
    assert len(calls)==1 and calls[0]['function']['name']=='check_value'
    assert json.loads(calls[0]['function']['arguments'])=={'value':17}
    write(path,{'model':r['model'],'tool_call':calls[0],'usage':r.get('usage'),'checked_utc':now()})
    print('LOCAL STRUCTURED TOOL PREFLIGHT PASS',flush=True)


def plan():
    jobs=[]
    def add(label, cmd, kind, baseline=None):
        jobs.append({'label':label,'command':cmd,'family':kind,'baseline':baseline})
    for label,stamp in SANDBOX.items():
        add(label,['scripts/run_hermes_sandbox.py','--fixture',f'fixtures/{label}.json','--output',
                   str(EVIDENCE/'workflows'/label),'--no-push'], 'sandbox',f'runs/sandbox-workflows/{stamp}')
    for label,flags,stamp in [('linked-kanban-original',[],'20261125T143417Z'),
                              ('linked-kanban-clarified',['--clarified'],'20261125T144220Z')]:
        old='linked-kanban-'+('clarified-' if flags else '')+stamp
        add(label,['scripts/run_linked_kanban.py',*flags],'linked',f'runs/live-research/{old}')
    add('odyssey-one-shot',['scripts/cross_model_odyssey.py'],'one-shot','runs/live-research/odyssey-20261125T031352Z')
    add('odyssey-repair',['scripts/run_odyssey_repair.py'],'repair','runs/live-research/odyssey-repair-20261125T143630Z')
    for case,stamp in (('minor-fixed','144410'),('persistent','144722'),('persistent','150037')):
        source='run_case_initial.py' if stamp != '150037' else 'run_case_archived.py'
        cmd=[f'supervision-lab/scripts/{source}','--scenario',case]
        if stamp=='150037':
            cmd+=['--rules','supervision-lab/RULES-v2.md']
        add(f'early-supervision-{stamp}-{case}',cmd,'supervision',f'supervision-lab/runs/trial-20261124T{stamp}Z')
    cycles=read(REPLAY/'protocol/adaptive-20261124/cycles.json')
    for item in cycles:
        cycle=item['cycle']
        if cycle==12:
            continue
        case=item['condition']
        if item['kind']=='office':
            cmd=['scripts/run_office_cycle.py',str(cycle),case,item['rules']]
        elif item['kind']=='supervision':
            cmd=['supervision-lab/scripts/run_case.py','--scenario',case,'--rules',item['rules'],
                 *item.get('extra_flags',[])]
        add(f'adaptive-{cycle:02d}-{case}',cmd,item['kind'],item['run'])
    add('legacy-executed-pairs',['scripts/replay_archived_legacy.py'],'legacy','results-index.json')
    add('kanban-200',['scripts/run_hermes_kanban.py'],'kanban','runs/kanban-200/round-01')
    add('public-vendor-retrieval',['scripts/run_chariton_case.py'],'live-public','runs/live-research/chariton-20261124T182355Z')
    add('lineage-transport-probes',['scripts/run_lineage_probe.py'],'probe','runs/live-research/lineage-20261124T183124Z')
    return jobs



def previous_attempt_complete(row):
    if row['exit_code'] != 0:
        return False
    if row['family'] == 'supervision':
        for output in row['new_outcomes']:
            folder = EVIDENCE / output
            for log in folder.glob('jobs/*/codex-stderr.log'):
                if 'Failed to open last message file' in log.read_text(errors='replace'):
                    return False
    return True


def main():
    for _ in range(150):
        try:
            if health():
                break
        except OSError:
            pass
        time.sleep(4)
    else:
        raise RuntimeError('Local inference health never became ready.')
    verify_local()
    jobs=plan()
    logs=EVIDENCE/'campaign-logs'
    logs.mkdir(exist_ok=True)
    states=read(STATUS).get('finished',[]) if STATUS.exists() else []
    for job in jobs:
        key=job['label']
        if any(row['label']==key and previous_attempt_complete(row) for row in states):
            continue
        write(STATUS,{'model':TARGET,'plan':jobs,'active':job,'finished':states,'updated_utc':now()})
        print('START',key,now(),flush=True)
        kinds=job['family']
        parent=EVIDENCE/('supervision-lab' if kinds=='supervision' else 'live-research')
        before=set(parent.glob('*'))
        started=time.monotonic()
        with (logs/f'{key}.log').open('ab') as log:
            proc=subprocess.run([PYTHON,*job['command']],cwd=REPLAY,stdout=log,stderr=subprocess.STDOUT,check=False)
        outputs=[str(p.relative_to(EVIDENCE)) for p in sorted(set(parent.glob('*'))-before)]
        states.append({**job,'exit_code':proc.returncode,'elapsed_seconds':round(time.monotonic()-started,2),
                       'new_outcomes':outputs,'finished_utc':now()})
        write(STATUS,{'model':TARGET,'plan':jobs,'active':None,'finished':states,'updated_utc':now()})
        print('RECORDED',key,proc.returncode,flush=True)
    write(STATUS,{'model':TARGET,'plan':jobs,'active':None,'finished':states,'updated_utc':now(),'campaign_exited':True})
    print('CAMPAIGN EXITED',now(),flush=True)


if __name__=='__main__':
    with (ROOT/'runtime/cross-model/campaign.lock').open('a') as lease:
        fcntl.flock(lease,fcntl.LOCK_EX)
        main()
