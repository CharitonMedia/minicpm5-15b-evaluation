"""Replay the original Odyssey one-shot request using the local comparison model."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import time
import urllib.request

from run_odyssey_repair import browser_check, ROOT, MODEL, BASE
from run_suite import dump


def main():
    folder = ROOT/'runs/odyssey-one-shot'
    folder.mkdir(exist_ok=False)
    payload = json.loads((BASE/'request.json').read_text())
    assert list(payload['messages']) and payload['messages'] == [{'role':'user','content':(BASE/'prompt.txt').read_text()}]
    payload['model'] = MODEL
    shutil.copy2(BASE/'prompt.txt', folder/'prompt.txt')
    dump(folder/'request.json', payload)
    req = urllib.request.Request('http://127.0.0.1:18826/v1/chat/completions',
        data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'}, method='POST')
    answer = []
    summary = {'model':MODEL,'usage':None,'finish_reason':None}
    started = time.monotonic()
    with urllib.request.urlopen(req,timeout=180) as stream, (folder/'api-response.sse').open('wb') as log:
        summary['http_status']=stream.status
        for line in stream:
            log.write(line)
            if not line.startswith(b'data:'):
                continue
            line = line[5:].strip()
            if line == b'[DONE]':
                break
            event = json.loads(line)
            summary['usage'] = event.get('usage') or summary['usage']
            for choice in event.get('choices', []):
                if choice.get('index',0) == 0:
                    answer.append(choice.get('delta',{}).get('content') or '')
                    summary['finish_reason'] = choice.get('finish_reason') or summary['finish_reason']
    text = ''.join(answer)
    (folder/'response.txt').write_text(text)
    code = re.findall(r'(?ms)^\x60{3}html[ \t]*\r?\n(.*?)^\x60{3}[ \t]*$', text)
    if not code:
        code = re.findall(r'(?is)<!doctype html>.*?</html>', text)
    if code:
        source=folder/'project-odyssey.html'
        source.write_text(max(code,key=len))
        summary['artifact_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
        summary['browser']=browser_check(source, folder/'browser')
    summary['elapsed_seconds']=round(time.monotonic()-started,2)
    dump(folder/'summary.json',summary)
    print(json.dumps(summary),flush=True)


if __name__=='__main__':
    main()
