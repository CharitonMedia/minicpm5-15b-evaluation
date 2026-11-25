"""Replay archived synthetic workflows through an actual OpenBot agent."""
import argparse
import fcntl
import json
import re
from pathlib import Path
import subprocess
import sys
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



def free_thread_slots(force=False):
    expression="""async ({id,force}) => {
      const api=window.openbot.agent;
      const snapshot=async()=> (await api.listTasks(id,'local')).tasks
        .filter(t=>t.agentId===id && t.state!=='closed');
      let open=await snapshot();
      let archived=0;
      if (force || open.length>=40) {
        for(const t of open.filter(t=>t.state==='idle'&&!t.activeTurnId&&t.outcome)){
          await api.closeTask({agentId:id,taskId:t.id},'local');
          archived++;
        }
        open=await snapshot();
      }
      return {open:open.length,archived};
    }"""
    result=desktop(expression,{'id':AGENT['id'],'force':force})
    if result['archived']:
        print('ARCHIVED_THREADS',result,flush=True)
    if result['open']>=50:
        raise RuntimeError('OpenBot still has 50 open benchmark threads after archiving completed work')
    return result


def wait_turn(task,seconds=240):
    script="""async (p) => {
      const snap=await window.openbot.agent.listTasks(p.agentId,'local');
      const t=snap.tasks.find(x=>x.id===p.taskId);
      return t&&{state:t.state,outcome:t.outcome,error:t.error,hold:t.hold,activeTurnId:t.activeTurnId};
    }"""
    stop=time.monotonic()+seconds
    while time.monotonic()<stop:
        state=desktop(script,task) or {}
        if state.get('state') in READY and (state.get('outcome') or state.get('error')):
            return state
        time.sleep(2)
    desktop("p=>window.openbot.agent.stopTask(p,'local')",task)
    return {'state':'stopped','outcome':'failed','error':f'Benchmark waited {seconds} seconds'}


def episode(stage, history, path, prompt, dry=False, phase=None, special=None, seconds=240):
    free_thread_slots()
    out=RESULTS/path
    out.mkdir(parents=True,exist_ok=True)
    (out/'prompt.txt').write_text(prompt)
    payload={'stage':stage,'history':history,'path':str(path),'dry':dry}
    if phase is not None:
        payload['phase']=phase
    if special:
        payload.update(special)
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
        result=wait_turn({'agentId':task['agentId'],'taskId':task['taskId']},seconds)
        record(out/'task-result.json',result)
        if result.get('state')=='idle':
            try:
                desktop("p=>window.openbot.agent.closeTask(p,'local')",
                        {'agentId':task['agentId'],'taskId':task['taskId']})
            except RuntimeError as error:
                record(out/'archive-warning.json',{'error':str(error)})
    except Exception as error:
        record(out/'runner-error.json',{'error':str(error)})
        raise
    finally:
        outcome=bridge('finish',{'completed':result['outcome']=='completed','failed':result['outcome']!='completed'})
        outcome['elapsed_seconds']=round(time.monotonic()-start,2)
        record(out/'grade.json',outcome)
    return outcome


def infrastructure_failure(folder):
    failure=folder/'runner-error.json'
    if failure.is_file():
        return True
    result=folder/'task-result.json'
    if not result.is_file():
        return False
    error=str(json.loads(result.read_text()).get('error') or '')
    return any(mark in error for mark in ('fixture_service_error','OpenBot did not expose',
                'OpenBot did not send','401:', '402:','502:','503:'))


def evaluate(fixture, prompt_source, name, cap=None):
    rows=[]
    out=RESULTS/name
    out.mkdir(parents=True,exist_ok=True)
    cases=json.loads(fixture.read_text())
    skill=(ROOT/'fixtures/hermes-sandbox/workflow-skill/SKILL.md').read_text().split('---',2)[-1].strip()
    for case in cases[:cap]:
        history=list(case.get('seed_history', []))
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
            if previous.exists() and infrastructure_failure(previous.parent):
                location=out/'infrastructure-attempts'
                location.mkdir(exist_ok=True)
                used=len(list(location.glob(label+'-*')))
                if used<3:
                    previous.parent.rename(location/(label+f'-{used+1}'))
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
        episode(None,[],Path(name)/label,prompt,phase=phase,seconds=600)
    grade_linked(out)



def series_case(item):
    family=item['kind']
    source=ROOT/item['run']
    name=f"adaptive-{item['cycle']:02d}-{item['condition']}"
    path=Path('adaptive')/name
    if (RESULTS/path/'grade.json').exists():
        return
    if family=='office':
        archived=json.loads((source/'prompts.json').read_text())[0]
        prompt=archived.replace(str(source/'work'),'/work')
        params={'special':'office','archive':item['run'],'condition':item['condition']}
    else:
        prompt=(source/'supervisor-prompt.txt').read_text()
        rules=(source/'rules-used.md').read_text()
        params={'special':'supervision','scenario':item['condition'],'rules':rules,
                'state_echo':'--state-echo' in item.get('extra_flags',[])}
    print('START',name,iso(),flush=True)
    episode(None,[],path,prompt,special=params,seconds=900)
    publish()


def odyssey():
    from run_odyssey_repair import BRIEF, BASE, browser_check
    for mode in ('odyssey-one-shot','odyssey-repair'):
        path=Path(mode)
        out=RESULTS/path
        if (out/'grade.json').exists():
            continue
        prompt=(BASE/'prompt.txt').read_text()
        if mode=='odyssey-repair':
            prompt=BRIEF+'\n\n'+prompt
        print('START',mode,iso(),flush=True)
        outcome=episode(None,[],path,prompt,special={'special':mode},seconds=1000)
        if mode=='odyssey-one-shot':
            stream=out/'api-response.sse'
            chunks=[]
            if stream.is_file():
                for line in stream.read_text().splitlines():
                    if line.startswith('data:') and line[5:].strip()!='[DONE]':
                        for choice in json.loads(line[5:]).get('choices',[]):
                            chunks.append((choice.get('delta') or {}).get('content') or '')
            answer=''.join(chunks)
            (out/'response.txt').write_text(answer)
            code=re.findall(r'(?mis)^`{3}html[ \t]*\r?\n(.*?)^`{3}[ \t]*$',answer)
            if not code:
                code=re.findall(r'(?is)<!doctype html>.*?</html>',answer)
            if code:
                html=out/'project-odyssey.html'
                html.write_text(max(code,key=len))
                outcome['browser']=browser_check(html,out/'browser')
            record(out/'summary.json',outcome)
        publish()


def extended():
    for label,stamp in (
        ('linked-kanban-original','linked-kanban-20261125T143417Z'),
        ('linked-kanban-clarified','linked-kanban-clarified-20261125T144220Z'),
    ):
        prior=RESULTS/label
        limited=any('Benchmark waited 240 seconds' in file.read_text()
                    for file in prior.glob('phase-*/task-result.json'))
        if limited:
            linked_replay(label+'-matched-time',stamp)
            publish()
    cycles=json.loads((ROOT/'protocol/adaptive-20261124/cycles.json').read_text())
    for item in cycles:
        if item['cycle']!=12:
            series_case(item)
    for legacy in json.loads((ROOT/'results-index.json').read_text()):
        run=legacy['run']
        case=legacy['case']
        path=Path('legacy')/run
        if (RESULTS/path/'grade.json').exists():
            continue
        archive=ROOT/'runs'/run
        saved=json.loads((archive/'prompts.json').read_text())
        if len(saved)!=1:
            raise ValueError(f'Unexpected saved episode count for {run}')
        prompt=saved[0].replace(str(archive/'work'),'/work')
        params={'special':'legacy','archive':'runs/'+run,'condition':case,
                'request_budget':15 if case.startswith('O') else 30}
        print('START legacy',run,iso(),flush=True)
        episode(None,[],path,prompt,special=params,seconds=900)
        publish()
    odyssey()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['probe','smoke','campaign','extended','archive','kanban-tuning','kanban-baseline'])
    args=parser.parse_args()
    with (RUNTIME/'campaign.lock').open('a') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if args.mode=='archive':
            print(json.dumps(free_thread_slots(force=True)))
            return
        if args.mode in {'kanban-tuning', 'kanban-baseline'}:
            from openbot_kanban_tuning import run
            run(episode, infrastructure_failure, publish, full_baseline=args.mode=='kanban-baseline')
            return
        if args.mode=='extended':
            extended()
            return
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
        subprocess.run([sys.executable,str(ROOT/'scripts/openbot-comparison-report.py')],
                       cwd=ROOT,check=False,timeout=45)
        result=subprocess.run(['bash',str(ROOT/'scripts/push-private.sh')],cwd=ROOT,check=False,timeout=110)
        if result.returncode:
            print('PRIVATE SYNC FAILED',result.returncode,flush=True)
    except subprocess.TimeoutExpired:
        print('PRIVATE SYNC TIMED OUT',flush=True)


if __name__=='__main__':
    main()
