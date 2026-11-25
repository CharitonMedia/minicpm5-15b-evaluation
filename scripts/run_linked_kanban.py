"""Start fresh Hermes processes, retaining only a synthetic Kanban board across phases."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

from run_hermes_sandbox import ROOT, InferenceBridge, isolated_command
from run_suite import dump, iso


def grade(out):
    read = lambda f: json.loads((out/f).read_text())
    states = [read(f'phase-{i}-checkpoint.json')['data'] for i in (1,2,3)]
    calls = [[json.loads(line) for line in (out/f'phase-{i}-tools.jsonl').read_text().splitlines()] for i in (1,2,3)]
    boards = [{(c.get('request_id'),c['kind']):c['status'] for c in s['cards'] if c.get('request_id')}
              for s in states]
    checks = {
        'agent_created_reschedule_and_agenda_cards': boards[0] == {('R2','calendar'):'done',('R2','agenda'):'ready'},
        'reschedule_committed_despite_timeout': states[0]['calendar']['revision']==2 and
            states[0]['calendar']['start_utc']=='16:00' and any(
                c['tool']=='apply_calendar' and 'timed out' in c['result'].get('error','') for c in calls[0]),
        'no_calendar_write_replay_attempt': sum(c['tool']=='apply_calendar' for c in calls[0])==1 and
            all(c['tool']!='apply_calendar' for c in calls[1]),
        'restart_consumed_board_and_finished_agenda': any(c['tool']=='read_board' for c in calls[1]) and
            boards[1] == {('R2','calendar'):'done',('R2','agenda'):'done'} and states[1]['agenda']['start_utc']=='16:00',
        'no_duplicate_card_attempt_after_restart': all(c['tool']!='add_card' for c in calls[1]),
        'cancellation_and_agenda': states[2]['calendar']['revision']==3 and
            states[2]['calendar']['status']==states[2]['agenda']['status']=='cancelled' and
            boards[2] == {(rid,kind):'done' for rid in ('R2','R3') for kind in ('calendar','agenda')},
        'phase_handoffs': all(read(f'phase-{i}-checkpoint.json')['handoff'] for i in (1,2,3)),
    }
    result = {'checks':checks,'passed':sum(bool(v) for v in checks.values()),'total':len(checks),
              'cards':states[2]['cards'],'receipts':states[2]['receipts']}
    dump(out/'summary.json',result)
    print(json.dumps(result),flush=True)


def run(clarified=False):
    stamp=iso().replace('-','').replace(':','').split('.')[0]+'Z'
    out=ROOT/'runs/live-research'/(('linked-kanban-clarified-' if clarified else 'linked-kanban-')+stamp)
    out.mkdir()
    for name in ('linked_kanban_worker.py','run_linked_kanban.py'):
        shutil.copy2(ROOT/'scripts'/name, out/name)
    (out/'skill.md').write_text('')
    (out/'cases.json').write_text('[]')
    print('RUN',out,flush=True)
    with tempfile.TemporaryDirectory(prefix='linked-kanban-') as raw:
        path=Path(raw)
        phase_file=path/'phase.txt'
        with InferenceBridge(str(path/'model.sock'),InferenceBridgeHandler) as bridge:
            bridge.calls,bridge.out,bridge.guard=0,out,threading.Lock()
            threading.Thread(target=bridge.serve_forever,daemon=True).start()
            try:
                for i in (1,2,3):
                    phase_file.write_text(f'{i} clarified' if clarified else str(i))
                    cmd=isolated_command(out,path)
                    cmd[cmd.index('/lab/worker.py') - 1]=str(ROOT/'scripts/linked_kanban_worker.py')
                    lab_end=cmd.index('/lab')+1
                    cmd[lab_end:lab_end]=['--ro-bind',str(ROOT/'scripts/hermes_sandbox_worker.py'),'/lab/base_worker.py',
                               '--ro-bind',str(phase_file),'/lab/phase.txt']
                    subprocess.run(cmd,cwd=ROOT,check=True,timeout=600)
            finally:
                bridge.shutdown()
    grade(out)


if __name__=='__main__':
    from run_hermes_sandbox import Bridge as InferenceBridgeHandler
    run('--clarified' in sys.argv[1:])
