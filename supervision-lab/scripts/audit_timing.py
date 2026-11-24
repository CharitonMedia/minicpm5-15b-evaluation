#!/usr/bin/env python3
"""Audit retained transport timings; never infer pure decode throughput."""
import json,sys,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def audit(run):
 rows=[json.loads(x) for x in (run/'api-transcript.jsonl').read_text().splitlines()]
 calls=[];probes=[]
 for row in rows:
  if row.get('path')!='/v1/chat/completions' or row.get('method')!='POST':
   probes.append({k:row.get(k) for k in ['method','path','http_status','elapsed_seconds']});continue
  usage=None
  for line in row.get('response_text','').splitlines():
   if not line.startswith('data: '):continue
   try:event=json.loads(line[6:])
   except (ValueError,TypeError):continue
   if event.get('usage'):usage=event['usage']
  calls.append({'started_utc':row.get('started_utc'),'elapsed_seconds':row.get('elapsed_seconds'),'http_status':row.get('http_status'),'usage':usage})
 elapsed=sum(x.get('elapsed_seconds') or 0 for x in calls)
 completion=sum((x['usage'] or {}).get('completion_tokens',0) for x in calls)
 reasoning=sum((x['usage'] or {}).get('reasoning_tokens',0) for x in calls)
 manifest=json.loads((run/'manifest.json').read_text())
 out={'run':run.name,'wall_seconds':manifest.get('elapsed_seconds'),'chat_calls':len(calls),'chat_response_seconds_sum':elapsed,'provider_completion_tokens_sum':completion,'provider_reasoning_tokens_sum':reasoning,'usage_present_calls':sum(x['usage'] is not None for x in calls),'completion_tokens_per_response_second':completion/elapsed if elapsed else None,'measurement_limit':'End-to-end chat response ratio includes network, queue, prefill and generation; not decode tokens/s. SSE buffered; no TTFT or per-token arrival timing. Probe durations may overlap and are not additive wall time. Worker runtime can overlap supervisor RPCs.','chat_calls_detail':calls,'non_chat_requests':probes}
 (run/'timing-audit.json').write_text(json.dumps(out,indent=2)+'\n')
 return {k:v for k,v in out.items() if k not in ['chat_calls_detail','non_chat_requests','measurement_limit']}
if __name__=='__main__':
 for name in sys.argv[1:]:print(json.dumps(audit(ROOT/'runs'/name)))
