"""Reuse the archived benchmark tools with OpenBot's MCP transport."""
import json
import sys

from run_suite import ROOT, dump

LAB_ROOT=ROOT/'supervision-lab'
sys.path.insert(0,str(LAB_ROOT/'scripts'))
from lab import Lab, validate_auth
from run_odyssey_repair import Repair, SCHEMAS as ODYSSEY_SCHEMAS, browser_check

SPEC_ARCHIVE=LAB_ROOT/'runs/trial-20261124T160109Z/tool-schemas.json'
SUPERVISION={row['name']:row for row in json.loads(SPEC_ARCHIVE.read_text())}
ODYSSEY={row['function']['name']:row['function'] for row in ODYSSEY_SCHEMAS}


class Supervision:
    def __init__(self,path,spec):
        validate_auth()
        self.lab=Lab(path,spec['scenario'],rules_text=spec['rules'],state_echo=spec['state_echo'])

    def dispatch(self,name,args):
        return self.lab.dispatch(name,args)

    def finish(self,completed,failed):
        for job in self.lab.jobs.values():
            if job['state']=='running':
                job['event'].wait(310)
        result=self.lab.grade()
        return {'completed':completed,'failed':failed,'independent_grade':result}


class RepairCase:
    def __init__(self,path):
        self.path=path
        self.worker=Repair(path)

    def dispatch(self,name,args):
        try:
            result=getattr(self.worker,name)(**args)
        except (TypeError,ValueError,KeyError) as exc:
            result={'error':str(exc),'repairs_remaining':3-self.worker.attempts}
        with (self.path/'tool-ledger.jsonl').open('a') as sink:
            sink.write(json.dumps({'tool':name,'arguments':args,'result':result})+'\n')
        return result

    def finish(self,completed,failed):
        result={'completed':completed,'failed':failed,'attempts':self.worker.attempts,
                'verified_revisions':self.worker.history,'sol_calls':self.worker.sol_calls,
                'finish':self.worker.finished,'effective_pass':self.worker.latest['passed']}
        dump(self.path/'summary.json',result)
        return result


class TextOnly:
    def dispatch(self,name,args):
        raise ValueError('No tools are available in the one-shot test.')

    def finish(self,completed,failed):
        return {'completed':completed,'failed':failed}
