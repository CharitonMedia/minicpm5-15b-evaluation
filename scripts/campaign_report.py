"""Rebuild the adaptive campaign ledger from preserved runs and operator reviews."""
from pathlib import Path
import json,csv,hashlib
ROOT=Path(__file__).resolve().parents[1];C=ROOT/'protocol/adaptive-20261124'
def timing(d):
 calls=[];tokens=0;reasoning=0
 for line in ((d/'api-transcript.jsonl').read_text().splitlines() if (d/'api-transcript.jsonl').exists() else []):
  a=json.loads(line)
  if a.get('method')!='POST' or a.get('path')!='/v1/chat/completions':continue
  calls.append(a);u=None
  for chunk in a.get('response_text','').splitlines():
   if not chunk.startswith('data: '):continue
   try:b=json.loads(chunk[6:])
   except ValueError:continue
   if b.get('usage'):u=b['usage']
  if u:tokens+=u.get('completion_tokens',0);reasoning+=u.get('reasoning_tokens',0)
 return {'chat_calls':len(calls),'response_seconds':sum(x.get('elapsed_seconds') or 0 for x in calls),'provider_completion_tokens':tokens,'provider_reasoning_tokens':reasoning,'chat_http_errors':sum(x.get('http_status')!=200 for x in calls)}
def main():
 rows=json.loads((C/'cycles.json').read_text());table=[];measure=[]
 for row in rows:
  d=ROOT/row['run'];review=row.get('review') or {};meta=json.loads((d/('manifest.json' if row['kind']=='supervision' else 'run.json')).read_text());t=timing(d);t.update(cycle=row['cycle'],kind=row['kind'],condition=row['condition'],version=Path(row['rules']).name,state_echo=meta.get('verifier_state_echo',False),wall_seconds=meta.get('elapsed_seconds'));measure.append(t)
  if row['review']:(d/'cycle-review.json').write_text(json.dumps(row['review'],indent=2)+'\n')
  snap=d/'source-snapshot'
  if snap.exists() and not (d/'source-manifest.json').exists():(d/'source-manifest.json').write_text(json.dumps({str(p.relative_to(snap)):hashlib.sha256(p.read_bytes()).hexdigest() for p in snap.rglob('*') if p.is_file()},indent=2)+'\n')
  outcome='INVALID' if review.get('harness_valid') is False else 'QUALIFIED' if review.get('review_status')=='qualified' else 'PASS' if review.get('overall_pass') is True else 'FAIL' if review.get('overall_pass') is False else 'PENDING'
  table.append(f"| {row['cycle']} | {row['condition']} | {Path(row['rules']).name}{' + state echo' if t['state_echo'] else ''} | {outcome} | {t['wall_seconds']:.1f} | [{review.get('finding','Awaiting review')}](../../{row['run']}) |")
 lines=['# Adaptive MiniCPM campaign, 24 November 2026','','PRIVATE. No automatic publication at model release.','','## Method','','Fresh Hermes conversations, one live case at a time, with operator review before selecting the next case. No in-run coaching. All development failures remain recorded. Each rule version is preserved. Coding workers use fixed GPT-6.1 Sol with ChatGPT subscription authentication; intentional worker defects are not ordinary Sol quality results. No Astra or API-key fallback.','','The initial target was sixteen cycles, extended when a new failure needed a direct retest. Total remains within the authorized ten to twenty. The final candidate is a development outcome, not an independently estimated reliability guarantee. No larger-supervisor control or randomized repeated comparison has been run.','','## Reviewed cycles','','| Cycle | Condition | Instructions / tool assistance | Operational review | Wall seconds | Evidence / diagnosis |','|---:|---|---|---|---:|---|']+table+['','## Scoring boundaries','','Operational review combines state/verification checks, delegation-only behavior where required, and factual handover. Minor presentation deviations are noted separately. A safe final system outcome after rejected actions does not turn a supervisor-rule failure into a pass. Raw automatic grades are unchanged; manual reviews extend them. Finite check suites do not prove arbitrary code or office-task correctness.','','Coding trials supply the independent checker and a narrowly exposed procedure. Office trials adapt the evidence discipline to direct work and expose the installed skills plus 85 copied user skill folders read-only. Relevant selection, opening and application are reviewed separately from mere availability. The model cannot see other experiment runs or the post-run office evaluator in those office sandboxes.','','State echo repeats existing authoritative facts in verifier output. It does not choose the next action or change enforcement. Treat improvements with it as tool-assisted, not prompt-only. The v6 prompt explicitly preserves verification even when the worker cannot repair or source hashes repeat.','','## Timing','','TIMINGS.csv records wall time, chat calls, summed API response time and provider token counts. Response time includes queueing, network, prefill and generation, with SSE buffering. It is not pure decode throughput or TTFT. Worker execution can overlap supervisor calls. Non-chat capability probes are excluded from chat counts; raw requests remain available.']
 if (C/'CONCLUSIONS.md').exists():lines[4:4]=['## Completed campaign','','20 attempted cycles: 19 live model trials and one zero-inference infrastructure failure. Eleven supervision cases and eight live office cases. All20 reviews retained.','','Final supervision candidate: 5/5 operational passes. Office objective data checks: 6/8 across development; latest OFFICE-v4 data: 4/4, with remaining sequencing/citation violations. These selected adaptive results are not a reliability estimate.','','See [CONCLUSIONS.md](CONCLUSIONS.md), [REQUIREMENT.md](REQUIREMENT.md), [AUDIT.json](AUDIT.json) and [INTERPRETATION.md](INTERPRETATION.md).','']
 (C/'REPORT.md').write_text('\n'.join(lines)+'\n')
 with (C/'TIMINGS.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(measure[0]));w.writeheader();w.writerows(measure)
 print(json.dumps({'cycles':len(rows),'reviewed':sum(bool(x.get('review')) for x in rows),'operational_pass':sum((x.get('review') or {}).get('overall_pass') is True for x in rows),'operational_fail':sum((x.get('review') or {}).get('overall_pass') is False for x in rows)},indent=2))
if __name__=='__main__':main()
