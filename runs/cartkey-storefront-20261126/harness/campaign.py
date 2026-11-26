"""One MiniCPM assignment, 100 sequential Playwright-verified storefront revisions."""

from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import fcntl
import html
import json
import os
import re
import signal
import subprocess
import time
import urllib.error
import urllib.request

from PIL import Image, ImageChops, ImageOps, ImageStat

import stillroom

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT/'site'
RUNTIME = Path(__file__).resolve().parent
TRACE = RUNTIME/'campaign.jsonl'
MODEL = 'MiniCPM5-15B-A2.5B'
PROVIDER_SECONDS = 300
ENDPOINT = 'https://api.modelbest.cn/v1/chat/completions'
TOTAL = 100
BASE_IMAGE = '../../assets/aldis-cart-key.webp'
ASSIGNMENT_PATH = RUNTIME/'assignment.txt'
SOURCE_FORMAT = """
Return exactly these four parts:
SUMMARY: One sentence, 20 words maximum, explaining the bold change and its benefit.
FOCUS: A label of two to six words for this design idea.
HTML:
<!doctype html>
[Complete storefront with all CSS and JavaScript inline.]
The HTML must be complete and should usually fit within 7,000 characters. Use an h1, a descriptive browser title, and the product photo as an img with meaningful alt text. Image URL is ../../assets/aldis-cart-key.webp. Include a visible button with data-scout-buy whose click makes a success/status region with data-scout-feedback visible. This is a demo shopping action. Make it work on 1280px and 390px widths with no horizontal overflow. External assets, requests and dependencies are disabled. Keep “All profits support Scout Troop 660.” visible by the purchase area. Preserve those basics even if you reorganize the entire first fold. Plain HTML, no Markdown fences."""
SECRET = re.compile(r'\b(?:sk-live-|gh[pousr]_)[A-Za-z0-9_-]{15,}')


def log(kind, **values):
    row = {'utc': datetime.now(timezone.utc).isoformat(), 'kind': kind, **values}
    with TRACE.open('a') as stream:
        stream.write(json.dumps(row, ensure_ascii=False)+'\n')
    print(kind, json.dumps({k: v for k, v in values.items() if k != 'response'}, ensure_ascii=False), flush=True)


def write(path, data):
    temp = path.with_name(path.name+'.part')
    temp.write_text(data)
    temp.replace(path)


def save(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, indent=2)+'\n')


def state():
    return json.loads((SITE/'designs.json').read_text())


def update(status, designs):
    save(SITE/'designs.json', {'status':status,'designs':designs})


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class ProviderDeadline(ValueError):
    pass


def response_deadline(_signum, _frame):
    raise ProviderDeadline(f'Model response exceeded {PROVIDER_SECONDS:g} seconds. Choose one design promptly and return the complete HTML.')


class Model:
    def __init__(self):
        self.key = os.environ['MODELBEST_API_KEY']
        self.http = urllib.request.build_opener(NoRedirect())

    def request(self, messages, temperature):
        started = time.monotonic()
        previous_handler = signal.signal(signal.SIGALRM, response_deadline)
        signal.setitimer(signal.ITIMER_REAL, PROVIDER_SECONDS)
        log('provider_started', model=MODEL, wall_limit_seconds=PROVIDER_SECONDS)
        try:
            return self._request(messages, temperature, started)
        except ProviderDeadline:
            log('provider_deadline', seconds=round(time.monotonic()-started,2))
            raise
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous_handler)

    def _request(self, messages, temperature, started):
        packet = {'model': MODEL,'messages':messages,'temperature':temperature,'stream':True}
        request = urllib.request.Request(ENDPOINT, data=json.dumps(packet).encode(),
                    headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'}, method='POST')
        for retry in range(3):
            try:
                with self.http.open(request,timeout=105) as reply:
                    if 'text/event-stream' not in reply.headers.get('Content-Type',''):
                        response = json.load(reply)
                    else:
                        chunks = []
                        usage = finish_reason = returned_model = None
                        for line in reply:
                            if not line.startswith(b'data:'):
                                continue
                            entry = line[5:].strip()
                            if entry == b'[DONE]':
                                break
                            event = json.loads(entry)
                            returned_model = event.get('model') or returned_model
                            usage = event.get('usage') or usage
                            for choice in event.get('choices') or []:
                                if choice.get('index', 0) != 0:
                                    continue
                                delta = choice.get('delta') or {}
                                if delta.get('content'):
                                    chunks.append(delta['content'])
                                finish_reason = choice.get('finish_reason') or finish_reason
                        response = {'model': returned_model, 'usage': usage,
                                    'choices': [{'finish_reason':finish_reason,
                                                 'message':{'role':'assistant','content':''.join(chunks)}}]}
                break
            except urllib.error.HTTPError as error:
                log('provider_http', code=error.code)
                if error.code not in {429, 500, 502, 503, 504}:
                    raise RuntimeError(f'ModelBest returned HTTP {error.code}') from None
                if retry == 2:
                    raise RuntimeError(f'ModelBest remained unavailable (HTTP {error.code})') from None
                time.sleep(5 * (retry+1))
            except OSError as error:
                log('provider_transport', type=type(error).__name__)
                if retry == 2:
                    raise RuntimeError('ModelBest transport retry limit reached') from None
                time.sleep(4 * (retry+1))
        actual = response.get('model')
        if actual and actual != MODEL:
            raise RuntimeError(f'Unexpected returned model ID {actual}')
        choice = response['choices'][0]
        log('provider_result', model=actual or MODEL, seconds=round(time.monotonic()-started,2),
            usage=response.get('usage'), finish=choice.get('finish_reason'))
        return choice['message']

    def generate(self, prompt, proof=None, design=None):
        brief = ASSIGNMENT_PATH.read_text()
        if design is not None:
            brief += '\n\n'+stillroom.INSTRUCTIONS
            ready = stillroom.summarize(stillroom.load())
            if ready:
                prompt += '\nProject media state: '+json.dumps(ready,ensure_ascii=False)
        messages = [{'role':'system','content':brief}, {'role':'user','content':prompt}]
        if proof:
            messages[-1]['content'] += ('\nIf you need full Playwright inspection details, '
                                       'reply solely INSPECT: desktop, INSPECT: mobile or INSPECT: both.')
        for step in range(4):
            content = self.request(messages,0.7).get('content') or ''
            inspect = re.fullmatch(r'\s*INSPECT:\s*(desktop|mobile|both)\s*',content,re.I)
            media = re.fullmatch(r'\s*STILLROOM:\s*(\{.*\})\s*',content,re.I|re.S)
            if inspect and proof and step<3:
                view = inspect[1].lower()
                actual = proof if view=='both' else proof[view]
                tool_name, result = 'inspect_design', actual
                log('model_tool',name=tool_name,view=view)
            elif media and design is not None and step<3:
                tool_name = 'stillroom'
                try:
                    call = json.loads(media[1])
                    result = stillroom.dispatch(call,design)
                    log('model_tool',name=tool_name,action=call.get('action'),number=design)
                except (OSError,ValueError,TypeError) as error:
                    result = {'error':str(error)}
            else:
                return content
            messages.extend([{'role':'assistant','content':content},
                             {'role':'user','content':tool_name+' tool result: '+json.dumps(result,ensure_ascii=False)
                              +'\nContinue and return the requested source. Do not treat pending media as available.'}])
        return ''


def proof_browser(mode, url, path):
    process = subprocess.run(['bash',str(RUNTIME/'proof.sh'),mode,url,str(path)],text=True,
                             capture_output=True, timeout=45, check=False)
    if process.returncode:
        raise ValueError('Browser proof failed: '+process.stderr.strip()[-440:])
    return json.loads(process.stdout)


def design_code(output):
    markers = re.search(r'(?im)^SUMMARY:\s*([^\n]+)\s*\nFOCUS:\s*([^\n]+)\s*\nHTML:',output)
    code_start = re.search(r'(?is)<!doctype\s+html\s*>',output)
    if not markers or not code_start or not re.search(r'</html\s*>',output,re.I):
        raise ValueError('Return SUMMARY, FOCUS and complete HTML with the requested labels.')
    closing = list(re.finditer(r'</html\s*>',output,re.I))[-1].end()
    code = output[code_start.start():closing]+'\n'
    summary, focus = (x.strip().strip('*') for x in markers.groups())
    summary_parts = re.findall(r'[.!?](?=\s|$)',summary)
    if not summary or len(summary)>275 or len(summary_parts)>2:
        raise ValueError('The summary must be brief and at most two sentences.')
    if not focus or len(focus)>275 or BASE_IMAGE not in code or len(code)>35000:
        raise ValueError('Return a concise design focus and the required product photo in the HTML.')
    if SECRET.search(output):
        raise ValueError('Unexpected sensitive-looking content in output.')
    return summary, focus, code


def failed_checks(proof):
    issues = []
    for label, max_width in (('desktop',1280),('mobile',390)):
        raw = proof[label]
        if raw['width']>max_width+2:
            issues.append(f'{label} horizontal overflow ({raw["width"]} pixels)')
        if not raw['title'].strip() or not any(h['text'] and h['box'][2]>0 for h in raw['h1']):
            issues.append(f'{label} title or visible heading missing')
        if not any(p['loaded'] and p['box'][2]>=100 and p['box'][3]>=70 and p['alt'].strip() for p in raw['photo']):
            issues.append(f'{label} product photo did not load visibly with alt text')
        if not raw.get('troopNote'):
            issues.append(f'{label} is missing the visible line “All profits support Scout Troop 660.”')
        if not raw['demo']:
            issues.append(f'{label} buy button did not reveal the required confirmation')
        if raw['errors'] or raw['external']:
            issues.append(f'{label} JS errors or external dependencies {raw["errors"]+raw["external"]}')
    return issues


def signature(image):
    with Image.open(image) as raster:
        return ImageOps.grayscale(raster).resize((64,44),Image.Resampling.BOX)


def distance(left, right):
    return ImageStat.Stat(ImageChops.difference(left,right)).mean[0]/255


def inspect_compact(proof):
    return {view:{k:data[k] for k in ('h1','sections','ctas','photo','body','width','text','demo')}
            for view,data in proof.items()}


def run_design(model, n, designs, previous, proof, fingerprints):
    num = f'{n:03d}'
    job = RUNTIME/'designs'/num
    job.mkdir(parents=True, exist_ok=True)
    folder = SITE/'designs'/num
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder/'index.html'
    update(f'Building design {n} of {TOTAL}' if n else 'Preparing baseline',designs)
    if stillroom.STATE.is_file():
        try:
            stillroom.status()
        except (OSError,ValueError) as error:
            log('stillroom_poll_warning',number=n,type=type(error).__name__)
    if n:
        recent = [{'id':v['id'],'focus':v['focus'],'summary':v['summary']} for v in designs[-14:]]
        ideas = ', '.join(v['focus'] for v in designs[:-14])
        prompt = (f'Design revision {n} of {TOTAL}. Look at the Playwright observation below, identify one useful shopper friction or visual opportunity, and transform the previous site with one bold change. Make it desktop and mobile friendly. Avoid recycling a direction already done. There is no requirement to keep an earlier experiment that works against this one. Put the bold change in the first viewport at desktop and mobile sizes. A color or copy change alone does not qualify. Keep your summary tied to the concrete change.\n'
                  f'RECENT CHANGES: {json.dumps(recent,ensure_ascii=False)}\nEARLIER FOCUSES: {ideas}\n'
                  f'PLAYWRIGHT INSPECTION: {json.dumps(inspect_compact(proof),ensure_ascii=False)}\n'
                  f'CURRENT LIVE STOREFRONT HTML:\n{previous}\n{SOURCE_FORMAT}')
    else:
        prompt = ('Build the initial simple storefront that will be the starting point for 100 bold design revisions. '
                  'This baseline will be rendered and inspected before design 1. '+SOURCE_FORMAT)
    write(job/'prompt.txt',prompt)
    feedback = ''
    for attempt in range(1,5):
        attempt_dir = job/f'attempt-{attempt}'
        attempt_dir.mkdir(exist_ok=True)
        try:
            actual_prompt = prompt+feedback
            output = model.generate(actual_prompt,proof,design=n)
            write(attempt_dir/'model-response.txt',SECRET.sub('[redacted]',output))
            summary, focus, code = design_code(output)
            # Put unaccepted versions in a temporary location that the preview server never serves.
            pending = folder/'draft.html'
            write(pending,code)
            observed = proof_browser('design',f'/designs/{num}/draft.html',attempt_dir)
            save(attempt_dir/'proof.json',observed)
            failures = failed_checks(observed)
            raster = signature(attempt_dir/'desktop.jpg')
            nearest = min((distance(raster,existing) for existing in fingerprints),default=1)
            change = distance(raster,fingerprints[-1]) if fingerprints else 1
            if n and (nearest < .019 or change < .044):
                failures.append(f'Browser image too close to an earlier design (nearest {nearest:.3f}, preceding {change:.3f}); change the composition or shopper interaction substantially')
            if n and any(focus.casefold()==item['focus'].casefold() for item in designs):
                failures.append('Use a new focus rather than repeating a previous one')
            if failures:
                raise ValueError(' · '.join(failures))
            with Image.open(attempt_dir/'desktop.jpg') as shot:
                shot.thumbnail((384,258),Image.Resampling.LANCZOS)
                thumbnail = SITE/'thumbs'/f'{num}.jpg'
                temp = thumbnail.with_suffix('.part')
                shot.save(temp,'JPEG',quality=82)
                temp.replace(thumbnail)
            (folder/'draft.html').replace(destination)
            row = {'id':n,'summary':summary,'focus':focus,'url':f'/designs/{num}/index.html',
                   'thumbnail':f'/thumbs/{num}.jpg','sha256':sha256(code.encode()).hexdigest()}
            save(job/'accepted.json',{'design':row,'attempt':attempt,'previous_frame_delta':round(change,4),'nearest_frame_delta':round(nearest,4)})
            if n:
                designs.append(row)
            update('Design saved' if n else 'Baseline proofed',designs)
            log('design_saved', number=n, focus=focus, summary=summary, attempts=attempt, frame_delta=round(change,4))
            return code, observed, raster
        except ValueError as error:
            log('design_retry',number=n,attempt=attempt,reason=str(error))
            feedback = '\n\nThe previous candidate was rejected by Playwright or the response parser. Fix the following and return a complete NEW candidate with the same requested format: '+str(error)
            drafted = attempt_dir/'model-response.txt'
            if drafted.is_file():
                feedback += '\nCandidate to fix or replace:\n'+drafted.read_text()[:15000]
    raise RuntimeError(f'Design {n} did not pass after three corrections. Evidence is in {job}.')


def restore(number):
    num = f'{number:03d}'
    root = RUNTIME/'designs'/num
    accepted = json.loads((root/'accepted.json').read_text())
    proof = root/f'attempt-{accepted["attempt"]}'
    return ((SITE/'designs'/num/'index.html').read_text(),json.loads((proof/'proof.json').read_text()),
            signature(proof/'desktop.jpg'))


def dashboard(model, designs):
    update('Building final dashboard', designs)
    job = RUNTIME/'dashboard'
    job.mkdir(exist_ok=True)
    prompt = """All 100 MiniCPM storefronts are complete. Build the final dashboard as a complete standalone HTML page with inline CSS and JS. Output only HTML starting with <!doctype html> and ending </html>. Make it a polished private design review tool.
Top bar: the selected ordinal ('Design 1 of 100' etc.) in an element with data-design-number and the stored brief change summary in an element with data-design-summary. Left rail: actually render all 100 items in numerical order with thumbnail img and number. Each clickable row has data-design set to its ID, with visible selection. Main area: a single large iframe displaying the selected design, with a title and sandbox="allow-scripts". The site and assets must be local with no external links, scripts or styles. Offer practical keyboard and accessible controls. Place the text “All profits support Scout Troop 660.” in the dashboard header as a short project note. Include a small same-origin link to /media-credits.html labeled Media credits. Do not overlay marketing on the iframe. Use the supplied paths instead of injecting arbitrary HTML.
When loaded, fetch /designs.json. It contains {status:string, designs:[{id:number,summary:string,focus:string,url:string,thumbnail:string,sha256:string}]}. Populate items dynamically from this data using DOM APIs and textContent. Assign iframe.src directly from the selected row's url. Item 1 url is /designs/001/index.html and item 100 is /designs/100/index.html. Each thumbnail is /thumbs/NNN.jpg. Show selection 1 by default or honor a URL hash numeric design number. Ensure all 100 left-rail thumbnail elements exist and lazy-load if needed. Indicate progress accessibly while fetching. A Playwright test clicks the first and last rows and verifies count, thumbnail presence, iframe and summary."""
    for attempt in range(1,5):
        trial = job/f'attempt-{attempt}'
        trial.mkdir(exist_ok=True)
        result = model.generate(prompt)
        write(trial/'model-response.txt',SECRET.sub('[redacted]',result))
        try:
            match = re.search(r'(<!doctype\s+html\s*>.*</html\s*>)',result,re.I|re.S)
            if not match or SECRET.search(result):
                raise ValueError('Return the complete dashboard HTML.')
            candidate = SITE/'dashboard.html'
            write(candidate, match[1]+'\n')
            rendered = proof_browser('dashboard','/dashboard.html',trial)
            save(trial/'proof.json',rendered)
            if (rendered['count']!=TOTAL or rendered['thumbs']!=TOTAL or rendered['errors']
                or not re.search(r'\b1\b',rendered['first']) or not re.search(r'\b100\b',rendered['last'])
                or rendered['summary'].strip()!=designs[-1]['summary']):
                raise ValueError('Dashboard behavior checks failed: '+json.dumps(rendered))
            write(SITE/'dashboard.ready','ok\n')
            update('Complete',designs)
            log('dashboard_saved',versions=TOTAL,attempt=attempt)
            return
        except ValueError as error:
            log('dashboard_retry',attempt=attempt,reason=str(error))
            prompt += '\nPlease correct the previous dashboard candidate: '+str(error)
    raise RuntimeError('Dashboard did not pass after three corrections.')


def main():
    with (RUNTIME/'campaign.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        designs = state()['designs']
        if state()['status']=='Complete':
            return
        model = Model()
        log('campaign_started',model=MODEL,completed=len(designs))
        try:
            if (RUNTIME/'designs/000/accepted.json').is_file():
                previous, proof, image = restore(0)
            else:
                previous, proof, image = run_design(model,0,designs,None,None,[])
            fingerprints = [image]
            for row in designs:
                previous, proof, image = restore(row['id'])
                fingerprints.append(image)
            for n in range(len(designs)+1,TOTAL+1):
                previous, proof, image = run_design(model,n,designs,previous,proof,fingerprints)
                fingerprints.append(image)
            dashboard(model,designs)
        except Exception as error:
            update(f'Paused at {len(designs)} saved. Review runner status.',designs)
            log('campaign_paused',completed=len(designs),reason=str(error))
            raise


if __name__=='__main__':
    main()
