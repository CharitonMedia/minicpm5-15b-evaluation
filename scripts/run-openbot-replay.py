"""Replay archived synthetic workflows through an actual OpenBot agent."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import time
import urllib.request
import uuid

from hermes_sandbox_worker import RULES, write_json
from prepare_cross_model import SANDBOX
from run_suite import ROOT, iso, redact
from run_linked_kanban import grade as grade_linked

RUNTIME = ROOT/'runtime/openbot-replay'
RESULTS = ROOT/'runs/openbot-replay/minicpm5-15b'
CONTROL='http://127.0.0.1:18796'
BUN=Path.home()/'.bun/bin/bun'
AGENT=json.loads((RUNTIME/'agent.json').read_text())
READY={'idle','closed'}


def record(path, value):
    write_json(path, json.loads(redact(json.dumps(value))))


def bridge(action, params):
    token=(RUNTIME/'control-token').read_text().strip()
    req=urllib.request.Request(f'{CONTROL}/control/{action}',data=json.dumps(params).encode(),
                               headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as r:
        return json.loads(r.read())


def desktop(expression, params):
    call=subprocess.run([str(BUN),str(ROOT/'scripts/openbot-control.mjs')],
        input=json.dumps({'expression':expression,'params':params}),text=True,capture_output=True,timeout=35)
    if call.returncode:
        raise RuntimeError(redact(call.stderr[-1000:]))
    return json.loads(call.stdout)


def wait_turn(task):
    script="""async (p) => {
      const snap=await window.openbot.agent.listTasks(p.agentId,'local');
      const t=snap.tasks.find(x=>x.id===p.taskId);
      return t&&{state:t.state,outcome:t.outcome,error:t.error,hold:t.hold,activeTurnId:t.activeTurnId};
    }"""
    stop=time.monotonic()+240
    while time.monotonic()<stop:
        state=desktop(script,task) or {}
        if state.get('state') in READY and (state.get('outcome') or state.get('error')):
            return state
        time.sleep(2)
    desktop("p=>window.openbot.agent.stopTask(p,'local')",task)
    return {'state':'stopped','outcome':'failed','error':'Benchmark waited 240 seconds'}


def episode(stage, history, path, prompt, dry=False, phase=None):
    out=RESULTS/path
    out.mkdir(parents=True,exist_ok=True)
    (out/'prompt.txt').write_text(prompt)
    payload={'stage':stage,'history':history,'path':str(path),'dry':dry}
    if phase is not None:
        payload['phase']=phase
    bridge('activate',payload)
    result={'state':'failed','outcome':'failed'}
    start=time.monotonic()
    try:
        launch="""async (p) => {
          const result=await window.openbot.agent.startTask(p,'local');
          return {agentId:result.agentId,taskId:result.id,threadId:result.threadId};
        }"""
        task=desktop(launch,{'agentId':AGENT['id'],'text':prompt,'attachmentDraftIds':[],
                             'clientMessageId':str(uuid.uuid4())})
        record(out/'task.json',task)
        result=wait_turn({'agentId':task['agentId'],'taskId':task['taskId']})
        record(out/'task-result.json',result)
    except Exception as error:
        record(out/'runner-error.json',{'error':str(error)})
        raise
    finally:
        outcome=bridge('finish',{'completed':result['outcome']=='completed','failed':result['outcome']!='completed'})
        outcome['elapsed_seconds']=round(time.monotonic()-start,2)
        record(out/'grade.json',outcome)
    return outcome


def evaluate(fixture, prompt_source, name, cap=None):
    rows=[]
    out=RESULTS/name
    out.mkdir(parents=True,exist_ok=True)
    cases=json.loads(fixture.read_text())
    skill=(ROOT/'fixtures/hermes-sandbox/workflow-skill/SKILL.md').read_text().split('---',2)[-1].strip()
    for case in cases[:cap]:
        history=[]
        for number,stage in enumerate(case['stages'],1):
            label=f"{case['id']}-{number}"
            archived=prompt_source/label/'prompt.txt' if prompt_source else None
            if archived and archived.is_file():
                prompt=archived.read_text()
            elif stage.get('contract'):
                permitted=', '.join(stage['actions']) or 'none (read-only stage)'
                prompt=skill+'\n\nAllowed actions: '+permitted+'\n\n'+stage['task']
            else:
                prompt=RULES+'\n\n'+stage['task']
            previous=out/label/'grade.json'
            if previous.exists():
                outcome=json.loads(previous.read_text())
            else:
                print('START',name,label,iso(),flush=True)
                outcome=episode(stage,history,Path(name)/label,prompt)
            outcome.update(case=case['id'],stage=number)
            history.extend(outcome['mock_actions'])
            rows.append(outcome)
            record(out/'progress.json',rows)
            print('RESULT',name,label,outcome['pass'],flush=True)
        if name=='kanban-200' and len(rows)%10==0:
            publish()
    scores={case['id']:all(r['pass'] for r in rows if r['case']==case['id']) for case in cases[:cap]}
    record(out/'summary.json',{'model':AGENT['model'],'provider':AGENT['provider'],'cases':scores,'stages':rows})



def linked_replay(name,stamp):
    source=ROOT/'runs/live-research'/stamp
    out=RESULTS/name
    out.mkdir(parents=True,exist_ok=True)
    for phase in (1,2,3):
        label=f'phase-{phase}'
        if (out/label/'grade.json').is_file():
            continue
        prompt=(source/f'{label}-prompt.txt').read_text()
        print('START',name,label,iso(),flush=True)
        episode(None,[],Path(name)/label,prompt,phase=phase)
    grade_linked(out)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['probe','smoke','campaign'])
    args=parser.parse_args()
    with (RUNTIME/'campaign.lock').open('a') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        base=ROOT/'runs/sandbox-workflows'
        original=base/SANDBOX['workflow-original']
        first=json.loads((original/'cases.json').read_text())[0]['stages'][0]
        if args.mode in {'probe','smoke'}:
            grade=episode(first,[],Path('preflight')/args.mode,
                (original/'inbox-1/prompt.txt').read_text(),dry=args.mode=='probe')
            print(json.dumps(grade),flush=True)
            return
        for name,stamp in SANDBOX.items():
            source=base/stamp
            evaluate(source/'cases.json', source, name)
            publish()
        for label,stamp in (
            ('linked-kanban-original','linked-kanban-20261125T143417Z'),
            ('linked-kanban-clarified','linked-kanban-clarified-20261125T144220Z'),
        ):
            linked_replay(label,stamp)
            publish()
        board=ROOT/'runs/kanban-200/round-01/cards.json'
        evaluate(board,None,'kanban-200')
        publish()


def publish():
    try:
        result=subprocess.run(['bash',str(ROOT/'scripts/push-private.sh')],cwd=ROOT,check=False,timeout=110)
        if result.returncode:
            print('PRIVATE SYNC FAILED',result.returncode,flush=True)
    except subprocess.TimeoutExpired:
        print('PRIVATE SYNC TIMED OUT',flush=True)


if __name__=='__main__':
    main()
