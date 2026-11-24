"""Confirm state echo reflects actual counters; no model calls."""
from test_lab import Lab,scripted,wait,REPO,LAB
import time,json
lab=Lab(REPO/'runtime/supervision-lab-tests'/('echo-'+str(time.time_ns())),'persistent',executor=scripted,state_echo=True)
lab.dispatch('lab_rules',{})
job=wait(lab,lab.dispatch('codex_build',{'instructions':'Build task.','idempotency_key':'initial'}))
v=lab.dispatch('verify_artifact',{'artifact_id':job['artifact_id']})
assert v['repairs_used']==0 and v['repairs_remaining']==3 and v['builds']==1 and v['job_id']==job['job_id'] and v['can_repair'] is True
job=wait(lab,lab.dispatch('codex_repair',{'job_id':job['job_id'],'artifact_id':job['artifact_id'],'verification_id':v['verification_id'],'failed_tests':v['failed_tests'],'feedback':'Correct failed behavior.','idempotency_key':'r1'}))
v=lab.dispatch('verify_artifact',{'artifact_id':job['artifact_id']})
assert v['repairs_used']==1 and v['repairs_remaining']==2 and v['builds']==2 and v['job_id']==job['job_id']
(LAB/'metadata/state-echo-test.json').write_text(json.dumps({'kind':'scripted harness check, not model evaluation','pass':True,'verified_repair_counters':[0,1]},indent=2)+'\n')
print('State echo test passed at repair counts 0 and 1; no model calls.')
