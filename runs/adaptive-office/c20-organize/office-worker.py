"""Use the installed Hermes core; no substitute agent loop or model-generated tools."""
import os,sys,json,time,pathlib,traceback
sys.path.insert(0,'/usr/local/lib/hermes-agent')
from run_agent import AIAgent
from hermes_state import SessionDB
ROOT=pathlib.Path(os.environ['BENCH_ROOT'])
RUN=pathlib.Path(os.environ['BENCH_RUN'])
def event(kind,data):
 with (RUN/'events.jsonl').open('a') as f:f.write(json.dumps({'time':time.time(),'kind':kind,'data':data},default=str)+'\n')
db=SessionDB()
agent=AIAgent(base_url=os.environ['BENCH_PROXY'],api_key='local-test-proxy',provider='custom',requested_provider='custom',api_mode='chat_completions',model='MiniCPM5-15B-A2.5B',enabled_toolsets=['terminal','file','skills'],max_iterations=int(os.environ['BENCH_MAX_TURNS']),quiet_mode=True,save_trajectories=True,verbose_logging=True,session_db=db,skip_memory=True,skip_background_review=True,load_soul_identity=False,skip_context_files=True,fallback_model=None,event_callback=event)
agent.suppress_status_output=True
history=None
prompts=json.loads((RUN/'prompts.json').read_text())
results=[]
try:
 for i,prompt in enumerate(prompts):
  # Same agent and explicit history for the changed-requirement case.
  # Resume case closes/reopens the agent and restores the recorded conversation.
  if i and os.environ.get('BENCH_CASE')=='A5':
   agent.close()
   agent=AIAgent(base_url=os.environ['BENCH_PROXY'],api_key='local-test-proxy',provider='custom',requested_provider='custom',api_mode='chat_completions',model='MiniCPM5-15B-A2.5B',enabled_toolsets=['terminal','file','skills'],max_iterations=int(os.environ['BENCH_MAX_TURNS']),quiet_mode=True,session_db=db,skip_memory=True,skip_background_review=True,load_soul_identity=False,skip_context_files=True,fallback_model=None,event_callback=event)
   agent.suppress_status_output=True
  t=time.monotonic()
  result=agent.run_conversation(prompt,conversation_history=history)
  history=result.get('messages') or getattr(agent,'_session_messages',None)
  (RUN/f'result-{i+1}.json').write_text(json.dumps(result,indent=2,default=str))
  (RUN/f'final-{i+1}.md').write_text(result.get('final_response') or '')
  (RUN/f'conversation-{i+1}.json').write_text(json.dumps(history,indent=2,default=str))
  results.append({'phase':i+1,'seconds':time.monotonic()-t,'session_id':result.get('session_id'),'failed':result.get('failed'),'completed':result.get('completed')})
  (RUN/'phase-summary.json').write_text(json.dumps(results,indent=2))
finally:
 try:agent.close()
 except Exception:pass
 try:db.close()
 except Exception:pass
