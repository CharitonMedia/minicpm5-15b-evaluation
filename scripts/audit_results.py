"""Independent post-run checks; does not send prompts or repair model artifacts."""
from pathlib import Path
import json,re,hashlib,datetime,collections
ROOT=Path(__file__).resolve().parents[1]
rows=[]
for p in sorted((ROOT/'runs').glob('*/*/*/evaluation.json')):
 run=p.parent
 try:meta=json.loads((run/'run.json').read_text());mechanical=json.loads(p.read_text())
 except Exception:continue
 conversations=sorted(run.glob('conversation-*.json'))
 messages=json.loads(conversations[-1].read_text()) if conversations else []
 calls=[t.get('function',{}) for m in messages for t in m.get('tool_calls') or []]
 listed=sum(t.get('name')=='skills_list' for t in calls)
 viewed=[];file_reads=[]
 for t in calls:
  try:args=json.loads(t.get('arguments','{}'))
  except Exception:args={}
  if t.get('name')=='skill_view':viewed.append(args)
  if t.get('name')=='read_file' and 'SKILL.md' in args.get('path',''):file_reads.append(args.get('path'))
 terminal_skill_reads=[t.get('arguments','') for t in calls if t.get('name')=='terminal' and 'SKILL.md' in t.get('arguments','') and any(x in t.get('arguments','') for x in ['cat ','read_text','sed '])]
 notes=[]
 if listed and not viewed and not file_reads and not terminal_skill_reads:notes.append('Listed catalog but did not open skill instructions; catalog listing alone is not skill-use compliance.')
 if not listed:notes.append('Did not call skills_list as explicitly instructed.')
 result={'run':str(run.relative_to(ROOT/'runs')),'case':meta['case'],'phase':meta['phase'],'replicate':meta['replicate'],'elapsed_seconds':meta.get('elapsed_seconds'),'skill_catalog_calls':listed,'skill_view_calls':viewed,'skill_file_reads':file_reads,'terminal_skill_reads':terminal_skill_reads,'skill_content_opened':bool(viewed or file_reads or terminal_skill_reads),'notes':notes,'mechanical_checks':mechanical['automated_checks'],'manual_editorial_score':None,'source_entailment_verified':False}
 if meta['case']=='C3':
  f=run/'work/outputs/script.md'
  if f.exists():
   text=f.read_text();body=' '.join(l for l in text.splitlines() if not l.startswith('#'));words=len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'-]*",body))
   result.update(independently_counted_words=words,estimated_seconds_at_150_wpm=round(words*60/150,1),estimated_seconds_at_130_wpm=round(words*60/130,1))
 if meta['case']=='O4':
  f=run/'work/outputs/reconciliation.json'
  if f.exists():
   try:result.update(reported_total=json.loads(f.read_text()).get('total_due'),expected_total='371.75')
   except Exception:pass
 if meta['case']=='A3':
  f=run/'work/inputs/service-state.json'
  if f.exists():result['observed_service_state']=json.loads(f.read_text())
 if meta['case'].startswith('G'):
  result['retrieved_artifacts']=[str(x.relative_to(run/'work/outputs')) for x in (run/'work/outputs/sources').rglob('*') if x.is_file()] if (run/'work/outputs/sources').exists() else []
 rows.append(result)
out={'audit_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Mechanical and trace audit only. Null editorial scores are intentional. Skill relevance and factual entailment require review.','runs':rows}
(ROOT/'AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
counts=collections.Counter(r['phase'] for r in rows)
lines=['# Independent trace audit','','PRIVATE / EMBARGOED. Mechanical checks are not a substitute for editorial/source verification.','','Catalog listing and actual skill-content access are reported separately. The earlier screening field skills_inspected counted either skills_list or skill_view; it must not be read as proof that an applicable skill was used.','','| Run | Catalog calls | Skill content opened | Seconds |','|---|---:|---|---:|']
for r in rows:lines.append(f"| {r['run']} | {r['skill_catalog_calls']} | {r['skill_content_opened']} | {r['elapsed_seconds']:.1f} |")
lines+=['','Completed records by phase: '+str(dict(counts)), '','No creative or research task is assigned a fabricated ready-to-publish score.']
(ROOT/'AUDIT.md').write_text('\n'.join(lines)+'\n')
print('Audited',len(rows),'completed records')
