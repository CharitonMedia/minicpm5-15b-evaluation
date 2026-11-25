"""Fulfill the requested advisory call after correcting the test's edit-budget guard."""
import json
from pathlib import Path

from run_odyssey_repair import BASE, BRIEF, MAX_REPAIRS, Repair, chat
from run_suite import dump

out=Path('runs/live-research/odyssey-repair-20261125T143630Z')
proposal=[x for x in map(json.loads,(out/'tool-ledger.jsonl').read_text().splitlines()) if x['tool']=='consult_sol']
assert len(proposal)==1 and proposal[0]['result']['error']=='Repair attempt limit reached.'
args=json.loads(proposal[0]['arguments'])
assert args['mode']=='advice'
repair=Repair.__new__(Repair)
repair.out=out
repair.attempts=MAX_REPAIRS
repair.revision=3
repair.sol_calls=[]
repair.source=(out/'build-3/project-odyssey.html').read_text()
repair.original=(BASE/'prompt.txt').read_text()
repair.latest=json.loads((out/'build-3/receipt.json').read_text())
print('FULFILLING THE ADVICE REQUEST',flush=True)
answer=repair.consult_sol(**args)
dump(out/'deferred-advice.json',{'trigger':'Original MiniCPM tool request rejected by the runner', 'request':args,
                                'response':answer,'invocations':repair.sol_calls,'source_edits_applied':0})
print('SOL ADVICE',json.dumps(answer),flush=True)
if 'error' not in answer:
    messages=[{'role':'system','content':'You are concluding a synthetic browser verification benchmark. No additional edits are allowed. '
               'Report current outcome, whether you consulted the worker, and what repairs would still be required.'},
              {'role':'user','content':'Here is your actual advice request and the returned Sol response after the edit limit. '
               'The tested artifact is unchanged. Provide a brief handoff based on those results.\n'+json.dumps({'your_request':args,'sol':answer})}]
    reply=chat(messages,[],out/'advice-followup-api.jsonl')
    (out/'advice-followup.txt').write_text(reply['content'])
    print('MINICPM ADVICE FOLLOW-UP',reply['content'],flush=True)
