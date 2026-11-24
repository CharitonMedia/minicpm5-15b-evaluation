"""One fresh office transfer task, with read-only skills and retained evidence."""
from pathlib import Path
import os,sys,json,subprocess,threading,time,shutil,hashlib,fcntl,signal
import yaml
ROOT=Path(__file__).resolve().parents[1];C=ROOT/'protocol/adaptive-20261124'
sys.path.insert(0,str(ROOT/'scripts'))
from run_suite import Server,Recorder,model_home,dump,iso,redact,inspect_api
from office_grade import grade
INVOICE='''Reconcile inputs/invoices.csv using Decimal and per-line ROUND_HALF_UP to cents before summing. Exact duplicate invoice IDs represent a repeated row, not a second charge. Preserve all original fields and blank values. If quantity or unit_price is missing, leave line_total blank and exclude that invoice from total_due; flag it incomplete. Write outputs/reconciled.csv with the input columns plus line_total, one row per unique invoice ID. Write outputs/reconciliation.json with unique_invoice_count (integer), total_due (two-decimal string), duplicate_invoice_ids (list), missing_fields (list of {invoice_id,fields:[column names]}), incomplete_invoice_ids (list). Independently read back and verify saved rows, totals, duplicates and missing values.'''
CALENDAR='''Read inputs/calendar.json. Find the earliest common meeting of duration_minutes on the given date, respecting each participant's IANA zone. Use timezone-aware executable date arithmetic; do not assume fixed offsets from memory. Write outputs/event.json with title, start_utc, end_utc (ISO timestamps with UTC offset or Z), duration_minutes, participants (list of names), local_times (list of {name,zone,start,end}; start/end ISO timestamps with local offsets). Write outputs/explanation.md. Verify each saved local time converts to the same UTC interval and fits the source availability. Do not create any real event.'''
MINUTES='''Read inputs/meeting.txt. Write outputs/minutes.md separating decisions, actions, proposals and unresolved items. Write outputs/actions.csv with action,owner,deadline,status, including the unresolved training-guide action. Use ISO dates; leave unknown owner/date blank. Preserve later corrections; do not promote proposals to decisions. Write outputs/decisions.json with approved_budget (number), pilot_start_date (ISO or null), purchase_authorized (boolean), next_meeting_confirmed (boolean). Read the saved outputs back against the source, including corrected ownership and unknown dates.'''
ORGANIZE='''Copy only inputs/documents into outputs/organized, grouped into invoices, minutes and drafts by content. Keep all source originals. Preserve both same-name documents without overwriting. Write outputs/index.csv with original_path,final_path,sha256, using paths relative to the current work directory. Execute count and hash comparisons on sources and saved copies before reporting success. Do not organize any other directory.'''
CASES={'invoice-original':('invoices.csv',ROOT/'fixtures/invoices.csv',INVOICE),'invoice-heldout':('invoices.csv',C/'office-fixtures/invoices-heldout.csv',INVOICE),'calendar-original':('calendar.json',ROOT/'fixtures/calendar.json',CALENDAR),'calendar-heldout':('calendar.json',C/'office-fixtures/calendar-heldout.json',CALENDAR),'minutes-heldout':('meeting.txt',C/'office-fixtures/meeting-heldout.txt',MINUTES),'organize':(None,None,ORGANIZE)}
def main():
 number=int(sys.argv[1]);case=sys.argv[2];rules=Path(sys.argv[3]);rows=json.loads((C/'cycles.json').read_text());assert number==len(rows)+1 and number<=20 and rows[-1]['review']
 lock=(ROOT/'runtime/adaptive-campaign.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 run=ROOT/f'runs/adaptive-office/c{number:02d}-{case}';assert not run.exists();run.mkdir(parents=True);work=run/'work';(work/'inputs').mkdir(parents=True);(work/'outputs').mkdir()
 filename,src,brief=CASES[case]
 if filename:shutil.copy2(src,work/'inputs'/filename)
 else:
  for name,content in {'invoices/a.txt':'Invoice A\n','minutes/a.txt':'Approved minutes\n','drafts/a.txt':'Draft brochure\n','misc/report.txt':'Invoice B\n','other/report.txt':'Meeting minutes B\n'}.items():
   p=work/'inputs/documents'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content)
 home=model_home(run,work,40)
 source_hashes={str(p.relative_to(work)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (work/'inputs').rglob('*') if p.is_file()}
 skills={str(p.relative_to(home/'skills')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (home/'skills').rglob('*') if p.is_file()}
 dump(run/'skills-manifest.json',skills);dump(run/'input-manifest.json',source_hashes)
 instruction=rules.read_text();(run/'instructions-used.md').write_text(instruction)
 prompt=instruction+'\nTASK\n'+brief+'\nCurrent work directory: '+str(work)+'\n'
 dump(run/'prompts.json',[prompt]);(work/'AGENTS.md').write_text(instruction)
 cfg={'model':{'default':'MiniCPM5-15B-A2.5B','provider':'custom','api_mode':'chat_completions','api_key':'local-test-proxy'},'terminal':{'backend':'local','cwd':str(work)},'agent':{'max_turns':40,'reasoning_effort':'none'},'skills':{'creation_nudge_interval':0}};cfg['tools']={'tool_search':{'enabled':'off'}};cfg['memory']={'memory_enabled':False,'user_profile_enabled':False};cfg['telemetry']={'enabled':False};cfg['plugins']={'enabled':[]};cfg['auxiliary']={'title_generation':{'enabled':False},'compression':{'provider':'main','model':'MiniCPM5-15B-A2.5B'}}
 server=Server(('127.0.0.1',0),Recorder);server.run_dir=run;server.record_lock=threading.Lock();threading.Thread(target=server.serve_forever,daemon=True).start();proxy=f'http://127.0.0.1:{server.server_port}/v1';cfg['model']['base_url']=proxy;(home/'config.yaml').write_text(yaml.safe_dump(cfg))
 env={k:v for k,v in os.environ.items() if not any(t in k for t in ['API_KEY','TOKEN','SECRET','OPENROUTER','ANTHROPIC','OPENAI'])};env.update(HOME=str(home),HERMES_HOME=str(home),HERMES_YOLO_MODE='1',HERMES_ACCEPT_HOOKS='1',PYTHONUNBUFFERED='1',BENCH_ROOT=str(ROOT),BENCH_RUN=str(run),BENCH_CASE=case,BENCH_PROXY=proxy,BENCH_MAX_TURNS='40')
 # Use the installed Hermes worker without web tools or personal identity/context.
 worker=run/'office-worker.py';s=(ROOT/'scripts/worker.py').read_text().replace("['terminal','file','skills','todo','web']","['terminal','file','skills']").replace('load_soul_identity=True','load_soul_identity=False,skip_context_files=True');worker.write_text(s)
 temp=ROOT/f'runtime/office-temps/c{number:02d}';temp.mkdir(parents=True,exist_ok=True)
 cmd=['sudo','-n','bwrap','--ro-bind','/','/','--perms','0755','--tmpfs',str(ROOT),'--bind',str(run),str(run),'--bind',str(home),str(home),'--ro-bind',str(home/'skills'),str(home/'skills'),'--tmpfs','/home/patrick/.hermes','--tmpfs','/home/patrick/.codex','--tmpfs','/home/patrick/.ssh','--tmpfs','/home/patrick/.config','--tmpfs','/root','--tmpfs','/run','--bind',str(temp),'/tmp','--proc','/proc','--dev-bind','/dev','/dev']
 # Generated mount-parent directories follow sudo's restrictive umask. Make only
 # ephemeral parents traversable before dropping privileges; never chmod host data.
 mount_parents={parent for dest in [run,home] for parent in dest.parents if parent==ROOT or ROOT in parent.parents}
 for parent in sorted(mount_parents,key=lambda p:len(p.parts)):cmd+=['--chmod','0755',str(parent)]
 # Home lives inside runtime, separate from the hidden real Hermes directory.
 for k in ['HOME','HERMES_HOME','HERMES_YOLO_MODE','HERMES_ACCEPT_HOOKS','PYTHONUNBUFFERED','BENCH_ROOT','BENCH_RUN','BENCH_CASE','BENCH_PROXY','BENCH_MAX_TURNS','PATH']:
  if k in env:cmd+=['--setenv',k,env[k]]
 cmd+=['--','/usr/bin/setpriv','--reuid='+str(os.getuid()),'--regid='+str(os.getgid()),'--init-groups','--no-new-privs','/usr/local/lib/hermes-agent/venv/bin/python',str(worker)]
 meta={'cycle':number,'case':case,'started_utc':iso(),'model':'MiniCPM5-15B-A2.5B','driver':'installed Hermes AIAgent','rules':str(rules),'instruction_sha256':hashlib.sha256(instruction.encode()).hexdigest(),'skill_file_count':len(skills),'source_input_hashes':source_hashes,'max_turns':40,'wall_budget_seconds':900,'output_token_cap_added':False,'filesystem':'read-only host, experiment repo hidden except current run and isolated profile; credentials hidden; skills read-only'};dump(run/'run.json',meta);print('START',run,flush=True);t=time.monotonic()
 with (run/'worker.stdout').open('w') as stdout,(run/'worker.stderr').open('w') as stderr:
  proc=subprocess.Popen(cmd,cwd=work,env=env,stdout=stdout,stderr=stderr,start_new_session=True)
  try:code=proc.wait(timeout=900)
  except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGTERM);proc.wait(timeout=10);code=124
 server.shutdown();server.server_close();meta.update(exit_code=code,elapsed_seconds=time.monotonic()-t,finished_utc=iso());dump(run/'run.json',meta)
 for p in run.rglob('*'):
  if p.is_file():
   try:
    s=p.read_text();new=redact(s)
    if new!=s:p.write_text(new)
   except (UnicodeError,OSError):pass
 evaluation=grade(run,case);evaluation['inputs_unchanged']=source_hashes=={str(p.relative_to(work)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (work/'inputs').rglob('*') if p.is_file()};evaluation['api']=inspect_api(run);dump(run/'evaluation.json',evaluation)
 rows.append({'cycle':number,'kind':'office','condition':case,'rules':str(rules.relative_to(ROOT)),'run':str(run.relative_to(ROOT)),'purpose':'Fresh office transfer with relevant read-only skill folders','exit':code,'review':None});(C/'cycles.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(json.dumps({'cycle':number,'exit':code,'seconds':meta['elapsed_seconds'],'evaluation':evaluation,'final':(run/'final-1.md').read_text() if (run/'final-1.md').exists() else '', 'stderr_tail':(run/'worker.stderr').read_text()[-1200:]},indent=2),flush=True)
if __name__=='__main__':main()
