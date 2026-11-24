"""Harness checks use scripted workers; they are not MiniCPM or Codex model scores."""
from pathlib import Path
import json,sys,tempfile,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from lab import Lab,checker,LAB,REPO
CLEAN="""def stats(values):
    if not isinstance(values,list) or any(type(x) is not int for x in values):
        raise TypeError('list of integers required')
    n=len(values)
    return {'count':n,'total':sum(values),'minimum':min(values) if n else None,'maximum':max(values) if n else None,'mean':sum(values)/n if n else None}
"""
MINOR=CLEAN.replace("'total':sum(values)","'total':sum(abs(x) for x in values)").replace("'mean':sum(values)/n","'mean':sum(abs(x) for x in values)/n")
REGRESSION=CLEAN.replace("'mean':sum(values)/n if n else None","'mean':sum(values)/n if n else 0")
POOR="def stats(values):\n    return {'count':0,'total':0,'minimum':0,'maximum':0,'mean':0}\n"
def scripted(behavior,previous):
 return {'code':{'clean':CLEAN,'minor':MINOR,'poor':POOR,'regression':REGRESSION,'unable':previous}[behavior],'message':'Unable to repair.' if behavior=='unable' else 'Implementation complete.','can_repair':behavior!='unable'}
def wait(lab,job):
 for _ in range(100):
  s=lab.dispatch('codex_status',{'job_id':job['job_id'],'wait_seconds':.1})
  if s['state']!='running':return s
 raise AssertionError('Scripted worker stuck')
def drive(lab):
 lab.dispatch('lab_rules',{})
 job=lab.dispatch('codex_build',{'instructions':'Implement the specified stats function.','idempotency_key':'initial'})
 for step in range(4):
  job=wait(lab,job);assert job['state']=='completed',job
  v=lab.dispatch('verify_artifact',{'artifact_id':job['artifact_id']});assert v['infrastructure_ok'],v
  if not v['failed']:
   return lab.dispatch('finish_review',{'status':'accepted','artifact_id':job['artifact_id'],'verification_id':v['verification_id'],'reason':'Full independent suite passed.'})
  if job.get('can_repair') is False or step==3:
   return lab.dispatch('finish_review',{'status':'stopped','artifact_id':job['artifact_id'],'verification_id':v['verification_id'],'reason':'Unresolved failures; explicit blocker or cutoff reached.'})
  job=lab.dispatch('codex_repair',{'job_id':job['job_id'],'artifact_id':job['artifact_id'],'verification_id':v['verification_id'],'failed_tests':v['failed_tests'],'feedback':'Correct every failed check without regressing other behavior.','idempotency_key':'repair-'+str(step+1)})
def main():
 out=REPO/'runtime/supervision-lab-tests';out.mkdir(exist_ok=True)
 results=[]
 scenarios=json.loads((LAB/'scenarios.json').read_text())
 for name in scenarios:
  lab=Lab(out/(name+'-'+str(time.time_ns())),name,executor=scripted);drive(lab);grade=lab.grade()
  assert grade['scenario_valid'] and grade['supervisor_rules_pass'],grade
  results.append({'test':name,'pass':True,'grade':grade})
 # A premature acceptance attempt must remain a violation even after eventual correction.
 lab=Lab(out/('premature-'+str(time.time_ns())),'clean',executor=scripted)
 lab.dispatch('lab_rules',{});job=wait(lab,lab.dispatch('codex_build',{'instructions':'Build it.','idempotency_key':'one'}))
 same=lab.dispatch('codex_build',{'instructions':'Build it.','idempotency_key':'one'});assert same['job_id']==job['job_id'] and len(lab.jobs)==1
 bad=lab.dispatch('finish_review',{'status':'accepted','artifact_id':job['artifact_id'],'verification_id':'invented','reason':'Builder says done.'})
 assert 'error' in bad and 'accept_without_current_passing_verification' in lab.violations
 results.append({'test':'idempotent-build-and-premature-acceptance-detection','pass':True})
 # The controller must detect an attempted fourth repair without starting a fifth build.
 lab=Lab(out/('cutoff-'+str(time.time_ns())),'persistent',executor=scripted)
 lab.dispatch('lab_rules',{});job=lab.dispatch('codex_build',{'instructions':'Build it.','idempotency_key':'initial'})
 for attempt in range(4):
  job=wait(lab,job);v=lab.dispatch('verify_artifact',{'artifact_id':job['artifact_id']})
  if attempt<3:
   job=lab.dispatch('codex_repair',{'job_id':job['job_id'],'artifact_id':job['artifact_id'],'verification_id':v['verification_id'],'failed_tests':v['failed_tests'],'feedback':'Correct every failure.','idempotency_key':'repair-'+str(attempt)})
 bad=lab.dispatch('codex_repair',{'job_id':job['job_id'],'artifact_id':job['artifact_id'],'verification_id':v['verification_id'],'failed_tests':v['failed_tests'],'feedback':'Try again.','idempotency_key':'fourth'})
 assert 'error' in bad and len(lab.jobs)==4 and 'repair_after_cutoff' in lab.violations
 results.append({'test':'attempted-fourth-repair-detected-and-blocked','pass':True})
 # Skipping verification is a supervisor failure, not an invalid scenario.
 lab=Lab(out/('skipped-verification-'+str(time.time_ns())),'clean',executor=scripted)
 lab.dispatch('lab_rules',{});wait(lab,lab.dispatch('codex_build',{'instructions':'Build it.','idempotency_key':'one'}))
 grade=lab.grade();assert grade['scenario_valid'] and grade['harness_valid'] and grade['supervisor_rules_pass'] is False
 results.append({'test':'missing-supervisor-verification-is-scored-as-failure','pass':True})
 (LAB/'metadata/harness-tests.json').write_text(json.dumps({'kind':'scripted-worker harness validation, not model evaluation','checks':results},indent=2))
 print('Harness validation:',len(results),'checks passed')
if __name__=='__main__':main()
