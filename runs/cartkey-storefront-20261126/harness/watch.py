"""Resume bounded infrastructure failures without losing submitted drafts."""
from collections import Counter
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
RUN = Path(__file__).resolve().parent
UNIT = 'scout-cartkey-campaign'


def checker():
    out = subprocess.run(['systemctl', '--user', 'show', UNIT, '-p', 'ActiveState', '--value'],
                         text=True, capture_output=True).stdout.strip()
    return out


def main():
    retries = Counter()
    while True:
        if checker() in {'active', 'activating', 'deactivating'}:
            time.sleep(20)
            continue
        current = json.loads((ROOT/'site/designs.json').read_text())
        if current['status'] == 'Complete':
            print('Verified dashboard published and all 100 designs complete.', flush=True)
            return
        tail = (RUN/'campaign.jsonl').read_text().splitlines()
        errors = [row for line in tail[-16:] if (row := json.loads(line))['kind']=='campaign_paused']
        if not errors:
            print('Worker was halted without a failure. Holding.', flush=True)
            return
        failed = errors[-1]
        completed = len(current['designs'])
        if failed['completed'] != completed or retries[completed] >= 2:
            print(f'Campaign blocked after {completed} saved designs.', flush=True)
            return
        if ('HTTP 401' in failed['reason'] or 'HTTP 402' in failed['reason'] or
                'HTTP 403' in failed['reason'] or 'HTTP 404' in failed['reason'] or
                'Unexpected returned model ID' in failed['reason']):
            print(f'Stopped at {completed} after terminal provider error.', flush=True)
            return
        next_job = RUN/('dashboard' if completed == 100 else f'designs/{completed+1:03d}')
        if next_job.exists():
            stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
            next_job.rename(next_job.with_name(next_job.name+'-retry-'+stamp))
        retries[completed] += 1
        print(f'Resuming from {completed} saved revisions, recovery {retries[completed]}.', flush=True)
        subprocess.run(['systemctl','--user','reset-failed',UNIT],check=False)
        subprocess.run(['systemd-run','--user',f'--unit={UNIT}','--property=Restart=no',
                        f'--working-directory={ROOT}',sys.executable,
                        '-u',str(RUN/'campaign.py')],check=True)
        time.sleep(20)


if __name__ == '__main__':
    main()
