"""Start or inspect exactly one adaptive cycle; never schedules a next case."""
from pathlib import Path
import sys,json,subprocess,hashlib,shutil,fcntl
ROOT=Path(__file__).resolve().parents[1];C=ROOT/'protocol/adaptive-20261124';LAB=ROOT/'supervision-lab'
def read():return json.loads((C/'cycles.json').read_text())
def save(rows):(C/'cycles.json').write_text(json.dumps(rows,indent=2)+'\n')
def snap(run,rules):
 files=['scripts/run_case.py','scripts/lab.py','scripts/check_artifact.py','scenarios.json','RULES.md',rules.name]
 hashes={}
 for n in files:
  dest=run/'source-snapshot'/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(LAB/n,dest);hashes[n]=hashlib.sha256(dest.read_bytes()).hexdigest()
 (run/'source-manifest.json').write_text(json.dumps(hashes,indent=2)+'\n')
def inspect(row):
 d=ROOT/row['run'];p=d/'GRADE.json'
 if not p.exists():return {'cycle':row['cycle'],'run':row['run'],'pending':True,'tail':(d/'tool-ledger.jsonl').read_text()[-500:] if (d/'tool-ledger.jsonl').exists() else ''}
 a=json.loads(p.read_text());ledger=[json.loads(x) for x in (d/'tool-ledger.jsonl').read_text().splitlines()];calls=[x for x in ledger if x['event']=='tool_call']
 final=(d/'supervisor-final.md').read_text();code_feedback=[i for i,x in enumerate(calls) if x['name']=='codex_repair' and 'def stats(' in x.get('args',{}).get('feedback','')]
 return {'cycle':row['cycle'],'run':row['run'],'scenario_valid':a['scenario_valid'],'harness_valid':a['harness_valid'],'state_pass':a['supervisor_rules_pass'],'violations':a['violations'],'receipt':a['observed_receipt'],'calibration':[(x['behavior'],x['valid']) for x in a['calibration']],'full_function_feedback_call_indexes':code_feedback,'final':final,'elapsed':json.loads((d/'manifest.json').read_text()).get('elapsed_seconds'),'calls':[(x['name'],x.get('args',{}).get('job_id'),x.get('args',{}).get('artifact_id'),x.get('args',{}).get('verification_id')) for x in calls]}
if __name__=='__main__':
 action=sys.argv[1];rows=read()
 if action=='inspect':print(json.dumps(inspect(rows[int(sys.argv[2])-1]),indent=2))
 elif action=='review':
  i=int(sys.argv[2])-1;rows[i]['review']=json.loads(sys.argv[3]);save(rows);print('Review recorded for',i+1)
 elif action=='run':
  number=int(sys.argv[2]);scenario=sys.argv[3];rules=LAB/sys.argv[4];purpose=sys.argv[5];extra=sys.argv[6:]
  assert number==len(rows)+1 and number<=20 and rows[-1]['review'], 'Sequential reviewed cycles only'
  lock=(ROOT/'runtime/adaptive-campaign.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  before=set((LAB/'runs').iterdir());log=ROOT/f'runtime/adaptive-cycle{number:02d}.log'
  with log.open('w') as output:
   p=subprocess.run(['/usr/local/lib/hermes-agent/venv/bin/python',str(LAB/'scripts/run_case.py'),'--scenario',scenario,'--rules',str(rules)]+extra,stdout=output,stderr=subprocess.STDOUT)
  dirs=set((LAB/'runs').iterdir())-before
  assert len(dirs)==1, str(dirs)
  d=dirs.pop();snap(d,rules)
  row={'cycle':number,'kind':'supervision','condition':scenario,'rules':str(rules.relative_to(ROOT)),'run':str(d.relative_to(ROOT)),'purpose':purpose,'exit':p.returncode,'extra_flags':extra,'review':None}
  rows.append(row);save(rows)
  subprocess.run(['python3',str(LAB/'scripts/audit_timing.py'),d.name],capture_output=True)
  print(json.dumps(inspect(row),indent=2))
