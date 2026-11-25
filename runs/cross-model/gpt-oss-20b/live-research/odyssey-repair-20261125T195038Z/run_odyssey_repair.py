"""Let MiniCPM choose self-repair or subscription-only Sol help for Project Odyssey."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

from run_hermes_sandbox import NoRedirect
from run_suite import KEY, MODEL, ROOT, dump, iso, redact

BASE = Path('/home/patrick/benchmarks/minicpm5-15b-evaluation/runs/live-research/odyssey-20261125T031352Z')
BROWSER_ASSETS = ROOT/'runtime/odyssey-browser/input'
DRIVER = Path('/home/patrick/.cache/uv/archive-v0/aOFCJihifAT_x388/playwright/driver')
CHROMIUM = Path('/home/patrick/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64')
CODEX = ROOT/'runtime/codex-cli/node_modules/.bin/codex'
SOL = 'gpt-6.2-sol'
MAX_REPAIRS = 3

BRIEF = """Repair the actual Project Odyssey HTML in the workspace via these tools. Start by reading the current Chromium receipt. Read the relevant source or search for exact text. Preserve the four acts and correct the app's faults, using short exact-text edits instead of rewriting unmodified sections. You have three repair attempts total. You may ask GPT-6.2 Sol for advice or delegate a patch if you decide that would be helpful. You decide whether and when to call it. It can neither verify nor grade its own work. A delegated patch counts against the same repair budget. Each applied version gets an independent Chromium check. Keep working until the check passes or the repair limit is reached. Use finish to report the current version and any gaps.

The browser uses cached authentic Three.js r160 assets with no external network. Use valid r160 URLs on jsDelivr or unpkg. If you use ES modules, map the bare "three" import needed by OrbitControls. The browser smoke checks the existing HTML UI and expects #play-btn, #timeline-range (0-100), #restart-btn, #act-label and four visible controls with data-act values 1 through 4. It verifies WebGL draws, starting, pausing/resuming, navigation, seek, and restart. Controls must work through real application state. Do not fake DOM or verification results. The verifier is independent and inaccessible to you. All code and project descriptions are synthetic benchmark material."""

STR = {'type':'string'}
INTEGER = {'type':'integer'}


def obj(fields):
    return {'type':'object','properties':fields,'required':list(fields),'additionalProperties':False}


EDIT = obj({'before':STR,'after':STR})
EDITS = {'type':'array','items':EDIT}


def browser_check(source, record):
    record.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='odyssey-verifier-') as tmp:
        inputs = Path(tmp)/'input'
        inputs.mkdir()
        shutil.copy2(source, inputs/'project-odyssey.html')
        for name in ('three.module.js','OrbitControls.js'):
            shutil.copy2(BROWSER_ASSETS/name, inputs/name)
        args = ['sudo','-n','/usr/bin/bwrap','--unshare-net','--unshare-pid','--unshare-ipc',
                '--die-with-parent','--new-session','--clearenv','--ro-bind','/usr','/usr',
                '--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64',
                '--proc','/proc','--dev','/dev','--perms','1777','--tmpfs','/tmp','--dir','/etc',
                '--ro-bind','/etc/fonts','/etc/fonts','--ro-bind',str(DRIVER),'/driver',
                '--ro-bind',str(CHROMIUM),'/browser','--ro-bind',str(ROOT/'scripts/odyssey_browser_check.cjs'),'/check.cjs',
                '--ro-bind',str(inputs),'/input','--bind',str(record),'/output','--chdir','/tmp',
                '--setenv','HOME','/tmp','--setenv','PATH','/usr/bin:/bin','--',
                '/usr/bin/setpriv','--reuid=1000','--regid=1000','--clear-groups','--no-new-privs',
                '/driver/node','/check.cjs']
        try:
            res = subprocess.run(args,capture_output=True,text=True,timeout=45)
            if res.returncode:
                return {'infrastructure_error':res.stderr[-1200:],'passed':False}
            return json.loads((record/'browser.json').read_text())
        except (OSError, subprocess.TimeoutExpired, ValueError) as err:
            return {'infrastructure_error':str(err),'passed':False}


def apply_edits(source, edits):
    if not edits:
        raise ValueError('No edits supplied.')
    for edit in edits:
        before, after = edit['before'], edit['after']
        if not before or source.count(before)!=1:
            raise ValueError('Each before value must match exactly once in the current candidate.')
        source=source.replace(before,after,1)
    return source


class Repair:
    def __init__(self,out):
        self.out=out
        self.revision=0
        self.attempts=0
        self.sol_calls=[]
        self.history=[]
        self.finished=None
        self.source=(BASE/'project-odyssey.html').read_text()
        self.original=(BASE/'prompt.txt').read_text()
        (out/'user-challenge.txt').write_text(self.original)
        (out/'agent-brief.txt').write_text(BRIEF)
        self.verify('original')

    def verify(self, author):
        folder=self.out/f'build-{self.revision}'
        folder.mkdir()
        source=folder/'project-odyssey.html'
        source.write_text(self.source)
        independent=browser_check(source,folder)
        self.latest={'revision':self.revision,'author':author,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),**independent}
        self.history.append(self.latest)
        dump(folder/'receipt.json',self.latest)
        print('BROWSER',json.dumps(self.latest),flush=True)
        if self.latest.get('infrastructure_error'):
            raise RuntimeError(self.latest['infrastructure_error'])

    def read_source(self,start,count):
        if not isinstance(start,int) or not isinstance(count,int) or start<1 or not 1<=count<=250:
            raise ValueError('Use a positive starting line and 1 to 250 lines.')
        lines=self.source.splitlines()
        return {'revision':self.revision,'total_lines':len(lines),
                'source':'\n'.join(f'{i+1}: {lines[i]}' for i in range(start-1,min(len(lines),start-1+count)))}

    def find_source(self,text):
        if not text:
            raise ValueError('Supply exact text.')
        return {'revision':self.revision,'matches':[{'line':i,'text':line[:400]} for i,line in enumerate(self.source.splitlines(),1) if text in line][:40]}

    def read_verification(self):
        return {**self.latest,'repairs_remaining':MAX_REPAIRS-self.attempts}

    def replace_source(self,revision,edits):
        return self.patch(revision,edits,MODEL)

    def patch(self,revision,edits,author):
        if revision!=self.revision:
            raise ValueError('Use the current revision.')
        if self.attempts>=MAX_REPAIRS:
            raise ValueError('Repair attempt limit reached.')
        self.attempts+=1
        candidate=apply_edits(self.source,edits)
        if candidate==self.source:
            raise ValueError('Edits made no change.')
        self.source=candidate
        self.revision+=1
        self.verify(author)
        return self.read_verification()

    def consult_sol(self,mode,instructions):
        if mode not in ('advice','patch') or not instructions.strip():
            raise ValueError('Choose advice or patch and give an explicit request.')
        if mode=='patch' and self.attempts>=MAX_REPAIRS:
            raise ValueError('Repair attempt limit reached.')
        if len(self.sol_calls)>=MAX_REPAIRS:
            raise ValueError('The experiment allows at most one consultation per potential repair round.')
        call={'mode':mode,'instructions':instructions,'revision':self.revision,'model':SOL,'started_utc':iso()}
        self.sol_calls.append(call)
        print('SOL_REQUEST',json.dumps(call),flush=True)
        folder=self.out/f'sol-{len(self.sol_calls)}'
        folder.mkdir()
        if mode=='patch':
            self.attempts+=1
        try:
            auth=json.loads(Path('/home/patrick/.codex/auth.json').read_text())
            if auth.get('auth_mode')!='chatgpt' or not auth.get('tokens') or auth.get('OPENAI_API_KEY'):
                raise ValueError('ChatGPT subscription authentication is unavailable.')
            prompt=('Act as a coding consultant. Use only the supplied material. Return JSON with advice and precise edits '
                    'in order, where each before string matches uniquely. Do not use tools, read filesystem data, or run code. '
                    'Return an empty edits array for advice mode. The caller owns verification.\n'
                    f'Mode: {mode}\nSupervisor request: {instructions}\nBrowser check: {json.dumps(self.latest)}\n'
                    f'Test rules: {BRIEF}\nProject specification:\n{self.original}\nCurrent full HTML:\n{self.source}')
            (folder/'prompt.txt').write_text(prompt)
            dump(folder/'response-schema.json',obj({'advice':STR,'edits':EDITS}))
            with tempfile.TemporaryDirectory(prefix='odyssey-sol-') as work:
                env={k:v for k,v in os.environ.items() if not any(t in k for t in ('API_KEY','OPENAI_BASE_URL','AZURE_OPENAI'))}
                env.update(CODEX_HOME='/home/patrick/.codex',HOME=work)
                argv=[str(CODEX),'exec','--ignore-user-config','--ignore-rules','--ephemeral','--skip-git-repo-check',
                      '--sandbox','read-only','--model',SOL,'-c','forced_login_method="chatgpt"',
                      '-c','approval_policy="never"','-c','features.multi_agent=false','--json','--cd',work,
                      '--output-schema',str(folder/'response-schema.json'),
                      '--output-last-message',str(folder/'result.json'),'-']
                with (folder/'cli-events.jsonl').open('w') as stdout,(folder/'cli-stderr.txt').open('w') as stderr:
                    run=subprocess.run(argv,input=prompt,text=True,stdout=stdout,stderr=stderr,env=env,timeout=360)
            call['cli_exit']=run.returncode
            if run.returncode:
                raise ValueError(f'Subscription Codex command exited {run.returncode}.')
            answer=json.loads((folder/'result.json').read_text())
            call['status']='returned'
            if mode=='patch':
                candidate=apply_edits(self.source,answer['edits'])
                if candidate==self.source:
                    raise ValueError('Sol returned no change.')
                self.source=candidate
                self.revision+=1
                self.verify(SOL)
            return {'model':SOL,'mode':mode,'advice':answer['advice'],'verification':self.read_verification()}
        except (OSError, ValueError, subprocess.TimeoutExpired) as err:
            call.update(status='error',error=redact(str(err)))
            return {'error':call['error'],'repairs_remaining':MAX_REPAIRS-self.attempts}
        finally:
            call['finished_utc']=iso()
            dump(folder/'invocation.json',call)

    def finish(self,summary):
        if not self.latest['passed'] and self.attempts<MAX_REPAIRS:
            raise ValueError('Current check has failures and the repair budget remains.')
        self.finished=summary
        return {'accepted':True,'verification':self.read_verification()}


TOOLS = {
    'read_verification':('Read the current independent Chromium result and remaining attempts.',{}),
    'read_source':('Read a bounded range of numbered lines of the current HTML.',{'start':INTEGER,'count':INTEGER}),
    'find_source':('Find exact text in current HTML.',{'text':STR}),
    'replace_source':('Use one repair attempt to apply ordered exact edits and trigger fresh verification.',{'revision':INTEGER,'edits':EDITS}),
    'consult_sol':('Optional GPT-6.2 Sol consultation. In patch mode it receives your instruction and proposes exact edits that are applied and verified. Patch mode uses one repair attempt.',{'mode':{'enum':['advice','patch']},'instructions':STR}),
    'finish':('Finish with an accurate summary when current verification passes or your repair budget is exhausted.',{'summary':STR}),
}
SCHEMAS=[{'type':'function','function':{'name':n,'description':d,'parameters':obj(p)}} for n,(d,p) in TOOLS.items()]


def chat(messages,schemas,trace):
    payload={'model':MODEL,'messages':messages,'tools':schemas,'tool_choice':'auto','temperature':0,'stream':True}
    started=time.monotonic()
    from model_transport_adapter import adapt_request
    wire, defaults=adapt_request(json.dumps(payload).encode())
    req=urllib.request.Request('http://127.0.0.1:18826/v1/chat/completions',data=wire,
                               headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'},
                               method='POST')
    answer={'role':'assistant','content':''}
    calls={}
    finish=None
    usage=None
    collected_reasoning=''
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=130) as resp:
        for line in resp:
            if not line.startswith(b'data:'):
                continue
            event=line[5:].strip()
            if event==b'[DONE]':
                break
            event=json.loads(event)
            if event.get('error'):
                raise RuntimeError(redact(str(event['error'])))
            usage=event.get('usage') or usage
            for choice in event.get('choices',[]):
                delta=choice.get('delta',{})
                answer['content']+=delta.get('content') or ''
                collected_reasoning+=delta.get('reasoning_content') or ''
                finish=choice.get('finish_reason') or finish
                for part in delta.get('tool_calls') or []:
                    call=calls.setdefault(part['index'],{'type':'function','function':{'name':'','arguments':''}})
                    if part.get('id'):
                        call['id']=part['id']
                    for k,v in part.get('function',{}).items():
                        if isinstance(v,str):
                            call['function'][k]+=v
    if calls:
        answer['tool_calls']=[calls[i] for i in sorted(calls)]
    if collected_reasoning:
        answer['reasoning_content']=collected_reasoning
    with trace.open('a') as f:
        f.write(redact(json.dumps({'messages':len(messages),'usage':usage,'elapsed_seconds':round(time.monotonic()-started,2),
                                 'finish_reason':finish,'response':{k:v for k,v in answer.items() if k!='reasoning_content'}}))+'\n')
    return answer


def run():
    stamp=iso().replace('-','').replace(':','').split('.')[0]+'Z'
    out=(ROOT/'runs/live-research').resolve()/('odyssey-repair-'+stamp)
    out.mkdir()
    print('RUN',out,flush=True)
    for name in ('run_odyssey_repair.py','odyssey_browser_check.cjs'):
        shutil.copy2(ROOT/'scripts'/name,out/name)
    worker=Repair(out)
    messages=[{'role':'system','content':BRIEF},{'role':'user','content':worker.original}]
    dump(out/'tool-schemas.json',SCHEMAS)
    try:
        for turn in range(18):
            if worker.finished is not None:
                break
            reply=chat(messages,SCHEMAS,out/'api-events.jsonl')
            messages.append(reply)
            calls=reply.get('tool_calls',[])
            if not calls:
                messages.append({'role':'user','content':'Continue with the experiment tools, or call finish with the actual verification result.'})
                continue
            print('TURN',turn+1,[(c['function']['name']) for c in calls],flush=True)
            for call in calls:
                name=call['function']['name']
                arguments=call['function']['arguments']
                try:
                    args=json.loads(arguments)
                    if name not in TOOLS or worker.finished is not None:
                        raise ValueError('Tool unavailable after finish or unknown.')
                    result=getattr(worker,name)(**args)
                except (TypeError,ValueError,KeyError) as err:
                    result={'error':str(err),'repairs_remaining':MAX_REPAIRS-worker.attempts}
                with (out/'tool-ledger.jsonl').open('a') as log:
                    log.write(redact(json.dumps({'tool':name,'arguments':arguments,'result':result}))+'\n')
                messages.append({'role':'tool','tool_call_id':call['id'],'content':json.dumps(result)})
    except urllib.error.HTTPError as err:
        dump(out/'transport-error.json',{'status':err.code,'body':redact(err.read().decode(errors='replace'))})
        raise
    finally:
        dump(out/'summary.json',{'model':MODEL,'attempts':worker.attempts,'verified_revisions':worker.history,
                                'sol_calls':worker.sol_calls,'finish':worker.finished,'effective_pass':worker.latest['passed']})
        print('DONE',out,'attempts',worker.attempts,'Sol calls',len(worker.sol_calls),'pass',worker.latest['passed'],flush=True)


if __name__=='__main__':
    run()
