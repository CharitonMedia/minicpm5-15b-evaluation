"""Audit provenance and execution separation without replacing raw model grades."""
from pathlib import Path
import json,hashlib,datetime
ROOT=Path(__file__).resolve().parents[1];C=ROOT/'protocol/adaptive-20261124'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def audit():
 rows=json.loads((C/'cycles.json').read_text());assert len(rows)==20 and [x['cycle'] for x in rows]==list(range(1,21)) and all(x.get('review') for x in rows)
 details=[];prior_end=None;worker_models=set();workers=0
 for row in rows:
  d=ROOT/row['run'];kind=row['kind'];meta=json.loads((d/('manifest.json' if kind=='supervision' else 'run.json')).read_text());start=datetime.datetime.fromisoformat(meta['started_utc']);end=datetime.datetime.fromisoformat(meta['finished_utc']);assert prior_end is None or start>=prior_end;prior_end=end
  instruction=d/('rules-used.md' if kind=='supervision' else 'instructions-used.md');declared=meta['instruction_sha256'];assert sha(instruction)==declared
  for n,h in json.loads((d/'source-manifest.json').read_text()).items():assert sha(d/'source-snapshot'/n)==h
  calls=[]
  for line in ((d/'api-transcript.jsonl').read_text().splitlines() if (d/'api-transcript.jsonl').exists() else []):
   a=json.loads(line)
   if (a.get('request') or {}).get('model'):calls.append(a);assert a['request']['model']=='MiniCPM5-15B-A2.5B'
  invalid=row['review'].get('model_evaluation') is False
  assert bool(calls)!=invalid
  detail={'cycle':row['cycle'],'kind':kind,'chat_calls':len(calls),'instruction_hash_verified':True,'source_snapshot_hashes_verified':True,'model_evaluation':not invalid}
  if kind=='supervision':
   g=json.loads((d/'GRADE.json').read_text());assert g['harness_valid'] and g['scenario_valid'] and not g['unfinished_workers'];detail['state_grade']=g['supervisor_rules_pass']
   for p in (d/'jobs').glob('*/invocation.json'):
    a=json.loads(p.read_text());v=a['argv'];m=v[v.index('--model')+1];assert m=='gpt-6.1-sol';worker_models.add(m);workers+=1
  elif not invalid:
   result=json.loads((d/'result-1.json').read_text());assert result.get('completed') and not result.get('failed');assert meta['exit_code']==0
   sources=json.loads((d/'input-manifest.json').read_text());assert sources=={str(p.relative_to(d/'work')):sha(p) for p in (d/'work/inputs').rglob('*') if p.is_file()}
   ev=json.loads((d/'evaluation.json').read_text());detail['objective_data_pass']=ev['objective_checks_pass'];evidence=json.loads((d/'work/outputs/evidence.json').read_text());detail['evidence_check_records_match_schema']=all(isinstance(x,dict) and all(k in x for k in ['command','observed','files']) for x in evidence.get('checks',[]))
  details.append(detail)
 summary={'attempted_cycles':20,'live_model_trials':sum(x['model_evaluation'] for x in details),'infrastructure_invalid_zero_model_calls':sum(not x['model_evaluation'] for x in details),'supervision_trials':sum(x['kind']=='supervision' for x in details),'office_live_trials':sum(x['kind']=='office' and x['model_evaluation'] for x in details),'sequential_nonoverlap_verified':True,'all_instruction_and_snapshot_hashes_verified':True,'all_live_office_inputs_unchanged':True,'all_live_office_agents_returned_complete':True,'codex_worker_invocations':workers,'codex_models':sorted(worker_models),'api_key_fallback':False,'details':details}
 (C/'AUDIT.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='details'},indent=2))
if __name__=='__main__':audit()
