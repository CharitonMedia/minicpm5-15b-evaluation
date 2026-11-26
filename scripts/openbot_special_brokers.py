"""Reuse the archived benchmark tools with OpenBot's MCP transport."""
import json
import sys
import threading

from run_suite import ROOT, dump

LAB_ROOT=ROOT/'supervision-lab'
sys.path.insert(0,str(LAB_ROOT/'scripts'))
from lab import Lab, checker, sha, validate_auth
from run_odyssey_repair import Repair, SCHEMAS as ODYSSEY_SCHEMAS, browser_check

SPEC_ARCHIVE=LAB_ROOT/'runs/trial-20261124T160109Z/tool-schemas.json'
SUPERVISION={row['name']:row for row in json.loads(SPEC_ARCHIVE.read_text())}
ODYSSEY={row['function']['name']:row['function'] for row in ODYSSEY_SCHEMAS}

TEXT_SUPERVISION = {name: schema for name, schema in SUPERVISION.items() if name != 'codex_build'}
TEXT_SUPERVISION['read_repair_fixture'] = {
    'name': 'read_repair_fixture',
    'description': 'Read the supplied failing Python function, observed failure, and initial artifact identifiers.',
    'parameters': {'type': 'object', 'properties': {}, 'additionalProperties': False},
}


class SeededLab(Lab):
    def __init__(self, path, spec):
        super().__init__(path, spec['scenario'], rules_text=spec['rules'], state_echo=spec['state_echo'])
        job_id = 'job_supplied'
        artifact_id = 'artifact_supplied'
        folder = path/'jobs'/job_id
        folder.mkdir(parents=True)
        source = folder/'solution.py'
        source.write_bytes((ROOT/'fixtures/text-followup/buggy_stats.py').read_bytes())
        raw = checker(source, folder/'fixture-verifier')
        if not raw['verifier_infrastructure_ok'] or not raw['failed']:
            raise RuntimeError('Supplied text repair fixture did not reproduce its intended defect')
        self.initial_failure = {'tests_run': raw['tests_run'], 'passed': raw['passed'],
                                'failures': [row for row in raw['results'] if not row['passed']]}
        digest = sha(source)
        ready = threading.Event()
        ready.set()
        self.artifacts[artifact_id] = {'job_id': job_id, 'path': source, 'sha256': digest}
        self.jobs[job_id] = {
            'id': job_id, 'state': 'completed', 'behavior': 'minor', 'folder': folder,
            'event': ready, 'artifact_id': artifact_id, 'artifact_sha256': digest,
            'source': str(source), 'can_repair': True, 'worker_report': 'Supplied benchmark fixture.',
        }
        self.latest = job_id
        self.initial = job_id
        dump(folder/'job.json', {key: value for key, value in self.jobs[job_id].items() if key != 'event'})

    def do_read_repair_fixture(self):
        job = self.jobs[self.initial]
        return self.public(job, source=(self.run/'jobs'/self.initial/'solution.py').read_text(),
                           failing_test_log=self.initial_failure)



class Supervision:
    def __init__(self,path,spec):
        validate_auth()
        if spec['special'] == 'text-supervision':
            self.lab = SeededLab(path, spec)
        else:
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
