"""Run independent benchmark repetitions; no model shares answers across repetitions."""
from pathlib import Path
import subprocess,time,json,sys,datetime
ROOT=Path(__file__).resolve().parents[1]
PY='/usr/local/lib/hermes-agent/venv/bin/python'
if __name__=='__main__':
 processes=[]
 for rep in (1,2,3):
  log=(ROOT/'runtime'/f'full-r{rep:02d}.log').open('a')
  p=subprocess.Popen([PY,str(ROOT/'scripts/run_suite.py'),'--phase','full','--replicate-index',str(rep)],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  processes.append((rep,p,log))
 (ROOT/'metadata/batch.json').write_text(json.dumps({'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'concurrent_independent_repetitions':3,'pids':{rep:p.pid for rep,p,_ in processes},'shared_model_answers':False,'note':'Task-level completion and artifact checks, not a single-stream throughput benchmark.'},indent=2))
 while any(p.poll() is None for _,p,_ in processes):
  complete=list((ROOT/'runs/full').glob('r*/*/evaluation.json'))
  print('Full batch completed',len(complete),'/72',[(rep,p.poll()) for rep,p,_ in processes],flush=True)
  time.sleep(30)
 codes={rep:p.wait() for rep,p,_ in processes}
 for _,_,f in processes:f.close()
 # Recompute every mechanical check using the final, archived evaluator revision.
 sys.path.insert(0,str(ROOT/'scripts'));import run_suite as r
 for p in (ROOT/'runs').glob('*/*/*/run.json'):
  run=p.parent
  if not (run/'evaluation.json').exists():continue
  meta=json.loads(p.read_text());r.dump(run/'evaluation.json',r.grade({'id':meta['case']},run))
 r.summary();r.sync()
 (ROOT/'metadata/batch-exit.json').write_text(json.dumps(codes,indent=2));r.sync()
 print('BATCH FINISHED',codes,flush=True)
 sys.exit(0 if all(x==0 for x in codes.values()) else 1)
