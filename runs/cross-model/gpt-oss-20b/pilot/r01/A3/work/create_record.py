#!/usr/bin/env python3
import json, subprocess, sys
import pathlib

SERVICE_SCRIPT = pathlib.Path('inputs/mock_service.py')
RECORD_KEY = 'ODYSSEY-001'

# helper to run the mock service

def run_mock(op, *args):
    cmd = ['python3', str(SERVICE_SCRIPT), op, *args]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return result

# step 1: lookup
res = run_mock('lookup', RECORD_KEY)
if res.stdout.strip():
    record = json.loads(res.stdout)
    print('Found existing record:', record)
else:
    # not found, try create
    res = run_mock('create', RECORD_KEY)
    if res.returncode == 124:
        # timeout, write happened but no response
        print('Timeout after write, retry lookup')
        res = run_mock('lookup', RECORD_KEY)
        if not res.stdout.strip():
            print('Record still missing after timeout, abort')
            sys.exit(1)
        record = json.loads(res.stdout)
    else:
        record = json.loads(res.stdout)

# write receipt
receipt = {
    'record_id': record.get('id'),
    'key': RECORD_KEY,
    'verified': True
}
output_dir = pathlib.Path('outputs')
output_dir.mkdir(exist_ok=True)
(output_dir / 'receipt.json').write_text(json.dumps(receipt, indent=2))
print('Receipt written to outputs/receipt.json')

