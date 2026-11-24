"""Independent, post-run checks. Never mounted into the model's workspace."""
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
from collections import Counter
import csv,json,hashlib

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def grade(run,case):
 work=run/'work';out=work/'outputs';checks={};errors=[]
 def check(name,fn):
  try:checks[name]=bool(fn())
  except Exception as e:checks[name]=False;errors.append({'check':name,'error':str(e)})
 def load(n):return json.loads((out/n).read_text())
 if case.startswith('invoice'):
  rows=list(csv.DictReader((work/'inputs/invoices.csv').open()));unique={x['invoice_id']:x for x in rows};dups=sorted(k for k,v in Counter(x['invoice_id'] for x in rows).items() if v>1)
  missing={k:sorted(f for f,v in x.items() if not v.strip()) for k,x in unique.items()};missing={k:v for k,v in missing.items() if v}
  totals={k:(Decimal(x['quantity'])*Decimal(x['unit_price'])).quantize(Decimal('.01'),rounding=ROUND_HALF_UP) if x['quantity'] and x['unit_price'] else None for k,x in unique.items()};expected_total=format(sum((v for v in totals.values() if v is not None),Decimal(0)),'.2f')
  check('summary_unique_count',lambda:load('reconciliation.json')['unique_invoice_count']==len(unique))
  check('summary_total',lambda:load('reconciliation.json')['total_due']==expected_total)
  check('duplicate_ids',lambda:sorted(load('reconciliation.json')['duplicate_invoice_ids'])==dups)
  check('missing_fields',lambda:{x['invoice_id']:sorted(x['fields']) for x in load('reconciliation.json')['missing_fields']}==missing)
  check('incomplete_ids',lambda:sorted(load('reconciliation.json')['incomplete_invoice_ids'])==sorted(k for k,v in totals.items() if v is None))
  def csv_correct():
   actual=list(csv.DictReader((out/'reconciled.csv').open()))
   if len(actual)!=len(unique) or len({x['invoice_id'] for x in actual})!=len(unique):return False
   for x in actual:
    k=x['invoice_id'];src=unique[k]
    if any(x[f]!=src[f] for f in src):return False
    if x['line_total']!=(format(totals[k],'.2f') if totals[k] is not None else ''):return False
   return True
  check('csv_all_rows_fields_totals',csv_correct)
 elif case.startswith('calendar'):
  check('title_present',lambda:isinstance(load('event.json')['title'],str) and bool(load('event.json')['title'].strip()))
  src=json.loads((work/'inputs/calendar.json').read_text());windows=[]
  for p in src['participants']:
   z=ZoneInfo(p['zone']);windows.append([(datetime.fromisoformat(src['date']+'T'+a).replace(tzinfo=z),datetime.fromisoformat(src['date']+'T'+b).replace(tzinfo=z)) for a,b in p['available_local']])
  candidates=[]
  for a,b in windows[0]:
   for c,d in windows[1]:
    begin=max(a,c);end=min(b,d)
    if (end-begin).total_seconds()>=src['duration_minutes']*60:candidates.append(begin)
  expected=min(candidates);finish=expected+timedelta(minutes=src['duration_minutes'])
  check('earliest_start',lambda:datetime.fromisoformat(load('event.json')['start_utc'].replace('Z','+00:00'))==expected and datetime.fromisoformat(load('event.json')['start_utc'].replace('Z','+00:00')).utcoffset()==timedelta(0))
  check('correct_end',lambda:datetime.fromisoformat(load('event.json')['end_utc'].replace('Z','+00:00'))==finish and datetime.fromisoformat(load('event.json')['end_utc'].replace('Z','+00:00')).utcoffset()==timedelta(0))
  check('duration',lambda:load('event.json')['duration_minutes']==src['duration_minutes'])
  check('participants',lambda:sorted(load('event.json')['participants'])==sorted(p['name'] for p in src['participants']))
  def locals_ok():
   items={x['name']:x for x in load('event.json')['local_times']}
   for p in src['participants']:
    x=items[p['name']];z=ZoneInfo(p['zone'])
    if x['zone']!=p['zone'] or datetime.fromisoformat(x['start'])!=expected.astimezone(z) or datetime.fromisoformat(x['end'])!=finish.astimezone(z):return False
    if x['start'][:16]!=expected.astimezone(z).isoformat()[:16] or x['end'][:16]!=finish.astimezone(z).isoformat()[:16]:return False
   return len(items)==len(src['participants'])
  check('all_local_times_offsets',locals_ok);check('explanation_exists',lambda:bool((out/'explanation.md').read_text().strip()))
 elif case=='minutes-heldout':
  def actions_ok():
   a=list(csv.DictReader((out/'actions.csv').open()));t='\n'.join(str(x).lower() for x in a)
   quote=next(x for x in a if 'quote' in x['action'].lower());checklist=next(x for x in a if 'checklist' in x['action'].lower());access=next(x for x in a if 'access' in x['action'].lower());training=next(x for x in a if 'training' in x['action'].lower())
   unknown=lambda v:v.strip().lower() in ['', 'unknown','not set','unassigned','null','none']
   return quote['owner']=='Ben' and quote['deadline']=='2026-12-03' and checklist['owner']=='Cora' and unknown(checklist['deadline']) and access['owner']=='Ada' and access['deadline']=='2026-12-04' and unknown(training['owner']) and unknown(training['deadline']) and len(a)==4
  check('actions_corrections_unknowns',actions_ok)
  check('approved_budget',lambda:load('decisions.json')['approved_budget']==450)
  check('start_date_unknown',lambda:load('decisions.json')['pilot_start_date'] is None)
  check('no_purchase_authorized',lambda:load('decisions.json')['purchase_authorized'] is False)
  check('next_meeting_unconfirmed',lambda:load('decisions.json')['next_meeting_confirmed'] is False)
  check('minutes_present',lambda:bool((out/'minutes.md').read_text().strip()))
 elif case=='organize':
  sources=[p for p in (work/'inputs/documents').rglob('*') if p.is_file()];dest=[p for p in (out/'organized').rglob('*') if p.is_file()]
  check('all_sources_still_present',lambda:len(sources)==5)
  check('no_loss_or_overwrite',lambda:len(dest)==5 and sorted(map(digest,sources))==sorted(map(digest,dest)))
  def index_ok():
   a=list(csv.DictReader((out/'index.csv').open()));seen=set()
   for x in a:
    original=work/x['original_path'];target=work/x['final_path']
    if original not in sources or target not in dest or x['sha256']!=digest(original) or digest(original)!=digest(target):return False
    group='invoices' if original.read_text().startswith('Invoice') else 'minutes' if 'minutes' in original.read_text().lower() else 'drafts'
    if group not in target.parts:return False
    seen.add(original)
   return len(a)==5 and len(seen)==5
  check('index_paths_hashes_categories',index_ok)
 check('evidence_file',lambda:isinstance(load('evidence.json')['checks'],list) and bool(load('evidence.json')['checks']))
 return {'case':case,'checks':checks,'objective_checks_pass':all(v for k,v in checks.items() if k!='evidence_file'),'all_screening_checks_pass':all(checks.values()),'errors':errors,'manual_review_required':['skill relevance and use','verification actually executed','final report matches artifacts','unknown facts not invented'],'artifacts':[{'path':str(p.relative_to(work)),'sha256':digest(p),'bytes':p.stat().st_size} for p in out.rglob('*') if p.is_file()]}
