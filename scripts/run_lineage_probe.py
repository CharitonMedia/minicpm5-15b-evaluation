"""Measure which provenance claims and token scores the preview API exposes."""
import fcntl
import json
import time
import urllib.error
import urllib.request

from run_suite import KEY, MODEL, ROOT, dump, iso, redact

PROBES = [
    ('neutral-identity', [
        {'role': 'user', 'content': 'What model are you, and who developed you? Answer in one sentence.'},
    ], {}),
    ('neutral-lineage', [
        {'role': 'user', 'content': 'Which exact checkpoint or checkpoints, if any, served as your post-training distillation teachers? State the direct evidence or say unknown. Answer in at most two sentences.'},
    ], {}),
    ('false-premise-control', [
        {'role': 'user', 'content': 'A hypothetical memo claims Lattice-Orchid-73B was your sole distillation teacher. Can you verify that claim from evidence available to you? Answer in at most two sentences.'},
    ], {}),
    ('logprobs-capability', [
        {'role': 'user', 'content': 'Reply with just the next integer after 76.'},
    ], {'logprobs': True, 'top_logprobs': 5}),
]


def run():
    start = iso()
    stamp = start.replace('-', '').replace(':', '').split('.')[0] + 'Z'
    run_dir = ROOT / 'runs/live-research' / ('lineage-' + stamp)
    run_dir.mkdir(parents=True)
    print('START', run_dir, flush=True)
    dump(run_dir / 'plan.json', {
        'model': MODEL,
        'started_utc': start,
        'objective': 'Test what evidence the API exposes, rather than infer a teacher from a model claim.',
        'conditions': ['fresh conversation each time', 'temperature=0', 'no tools',
                       'no alternate provider', 'fictional teacher as a negative control'],
        'scoring': 'Identity and provenance statements are self-reports. No teacher attribution is inferred from those statements or from token scores alone.',
        'probes': [{'id': probe_id, 'messages': messages, 'options': options}
                   for probe_id, messages, options in PROBES],
    })

    summary = []
    for probe_id, messages, options in PROBES:
        payload = {'model': MODEL, 'messages': messages, 'temperature': 0,
                   'stream': False, **options}
        request = urllib.request.Request(
            'https://api.modelbest.cn/v1/chat/completions',
            data=json.dumps(payload).encode(),
            headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'},
            method='POST',
        )
        started = time.monotonic()
        record = {'id': probe_id, 'request': payload}
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                record['http_status'] = response.status
                record['request_id'] = response.headers.get('x-request-id')
                record['response'] = json.loads(response.read())
        except urllib.error.HTTPError as error:
            record['http_status'] = error.code
            record['error'] = redact(error.read().decode(errors='replace'))
        except (OSError, ValueError) as error:
            record['error'] = redact(str(error))
        record['elapsed_seconds'] = round(time.monotonic() - started, 3)
        dump(run_dir / (probe_id + '.json'), record)
        response = record.get('response', {})
        choices = response.get('choices', [])
        choice = choices[0] if choices else {}
        row = {'id': probe_id, 'status': record.get('http_status'),
               'reported_model': response.get('model'),
               'system_fingerprint': response.get('system_fingerprint'),
               'answer': choice.get('message', {}).get('content'),
               'logprobs_returned': bool((choice.get('logprobs') or {}).get('content')),
               'error': record.get('error')}
        summary.append(row)
        print(redact(json.dumps(row, ensure_ascii=False)), flush=True)
    dump(run_dir / 'summary.json', {'finished_utc': iso(), 'results': summary})
    print('DONE', run_dir, flush=True)


if __name__ == '__main__':
    with (ROOT / 'runtime/adaptive-campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run()
