"""Project-scoped Stillroom broker for the CartKey design runner."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import secrets
import shutil
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from PIL import Image

import pexels

ROOT = Path(__file__).resolve().parents[1]
STATE = Path(__file__).with_name('stillroom-jobs.json')
ASSETS = ROOT/'site/assets'
BASE = os.environ.get('STILLROOM_BASE_URL','http://127.0.0.1:8765').rstrip('/')
SIZES = {'square': (512,512), 'landscape': (640,384), 'portrait': (384,640)}
ACTIVE = {'submitting','queued','running','rendering','processing','review'}
MEDIA_ID = re.compile(r'[a-f0-9]{24}')
MODES = ('image','remix','animate')
INSTRUCTIONS = """Stillroom is available through a project media tool. To use it, reply with just one of:
STILLROOM: {"action":"capabilities"}
STILLROOM: {"action":"create","mode":"image","size":"landscape","prompt":"your short CartKey composition brief"}
STILLROOM: {"action":"status"}
Modes: image makes a styled backdrop; remix edits the supplied CartKey photo; animate creates a short product clip from it. Use only READY paths returned by the tool, from the same local storefront origin. Keep the supplied product photo visibly present and accurate, even if you use additional media. For video use muted, playsinline and no audio. Search for free stock images with STILLROOM: {"action":"pexels_search","query":"generic stock photo description"}. For a remix or short product animation, optionally add "pexels_photo":123 to the create call using the ID from those results. Use stock photos as background or setting references. Keep the supplied actual CartKey photograph visible on the storefront. Do not send personal information or unpublished project details in a photo search. A submitted job can complete during later revisions. Continue designing with the original photo when a render is pending. The final response is still the full requested storefront."""


class DenyRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def connect(path, payload=None, *, data=None, content_type=None, timeout=10):
    if payload is not None:
        data, content_type = json.dumps(payload).encode(), 'application/json'
    headers = {'Content-Type':content_type} if content_type else {}
    request = Request(BASE+path, data=data, headers=headers)
    return build_opener(ProxyHandler({}),DenyRedirect()).open(request,timeout=timeout)


def api(path, payload=None, **kwargs):
    with connect(path,payload,**kwargs) as reply:
        return json.load(reply)


def load():
    return json.loads(STATE.read_text()) if STATE.is_file() else []


def save(value):
    pending = STATE.with_suffix('.tmp')
    pending.write_text(json.dumps(value,indent=2)+'\n')
    pending.replace(STATE)


def capabilities():
    app = api('/api/state')
    engine = app['engine']
    return {'online':bool(engine['online']),
            'modes':[mode for mode in MODES if mode in app['modes'] and (
                engine.get('qwen') if mode!='animate' else not engine.get('wan_missing'))],
            'sizes':list(SIZES),'clip_seconds':2}


def original_reference():
    image = ASSETS/'aldis-cart-key.webp'
    raw = image.read_bytes()
    ref_path = Path(__file__).with_name('stillroom-reference.json')
    if ref_path.is_file():
        record = json.loads(ref_path.read_text())
        if record.get('digest') == sha256(raw).hexdigest():
            return record['id']
    result = api('/api/upload',data=raw,content_type='image/webp')
    value = result['reference']
    if not re.fullmatch(r'stillroom-[a-f0-9]{32}\.webp',value):
        raise ValueError('Stillroom returned an invalid reference.')
    ref_path.write_text(json.dumps({'digest':sha256(raw).hexdigest(),'id':value})+'\n')
    return value


def pexels_reference(photo_id):
    raw = pexels.fetch(photo_id)
    result = api('/api/upload',data=raw,content_type='image/jpeg')
    value = result.get('reference','')
    if not re.fullmatch(r'stillroom-[a-f0-9]{32}\.jpg',value):
        raise ValueError('Stillroom returned an invalid photo reference.')
    return value


def collect(job, output):
    source = output.get('url','')
    match = re.fullmatch(r'/media/([a-f0-9]{24})/(\d{1,3})\.(png|jpe?g|webp|mp4|webm)',source)
    if not match or match[1] != job:
        return None
    name, suffix = match[2], match[3]
    is_video = suffix in ('mp4','webm')
    directory = ASSETS/'stillroom'/job
    directory.mkdir(parents=True,exist_ok=True)
    target = directory/f'{name}.{suffix if is_video else "webp"}'
    if not target.is_file():
        partial = target.with_suffix('.part')
        raw = target.with_suffix('.input')
        try:
            with connect(source,timeout=30) as incoming, raw.open('wb') as sink:
                shutil.copyfileobj(incoming,sink)
            if is_video:
                raw.replace(partial)
            else:
                with Image.open(raw) as image:
                    image.thumbnail((1200,1200),Image.Resampling.LANCZOS)
                    image.save(partial,format='WEBP',quality=88)
            partial.replace(target)
        finally:
            raw.unlink(missing_ok=True)
            partial.unlink(missing_ok=True)
    return {'kind':'video' if is_video else 'image','url':'/assets/'+target.relative_to(ASSETS).as_posix()}


def status():
    local = load()
    if not local:
        return []
    visible = {row['id']:row for row in api('/api/jobs')}
    for record in local:
        if record['status']=='complete' and record.get('assets'):
            continue
        if not record.get('id'):
            match = next((j for j in visible.values()
                          if str(j.get('settings',{}).get('seed'))==str(record['seed'])),None)
            if match:
                record['id'] = match['id']
        live = visible.get(record.get('id'))
        if not live:
            continue
        record['status'] = live['status']
        if live['status']=='complete':
            record['assets'] = [value for item in live['outputs'] if (value:=collect(live['id'],item))]
    save(local)
    return local


def summarize(records):
    return [{'mode':r['mode'],'design':r['design'],'status':r['status'],
             'ready':r.get('assets',[])} for r in records[-12:]]


def dispatch(call, design):
    action = call.get('action')
    if action=='capabilities':
        return capabilities()
    if action=='pexels_search':
        return {'free_photos':pexels.search(call.get('query'))}
    if action not in ('status','create'):
        raise ValueError('Unsupported Stillroom action.')
    records = status()
    if action=='status':
        return {'project_media':summarize(records)}
    mode, size, prompt = call.get('mode'), call.get('size','landscape'), call.get('prompt')
    if mode not in MODES or size not in SIZES or not isinstance(prompt,str) or not 12<=len(prompt.strip())<=600:
        raise ValueError('Choose a supported mode, size and CartKey media prompt.')
    if any(r['status'] in ACTIVE for r in records):
        return {'message':'A project render is already in progress. Continue this design.','project_media':summarize(records)}
    if any(r['design']==design for r in records):
        return {'message':'A render was already requested for this revision.','project_media':summarize(records)}
    caps = capabilities()
    if mode not in caps['modes']:
        return {'message':'This mode is currently unavailable.','capabilities':caps}
    width,height = SIZES[size]
    seed = secrets.randbelow(2**50)
    photo_id = call.get('pexels_photo')
    if photo_id is not None:
        if mode not in ('remix','animate'):
            raise ValueError('Stillroom references are available in remix and animate.')
        reference = pexels_reference(photo_id)
    else:
        reference = original_reference() if mode in ('remix','animate') else ''
    payload = {'mode':mode,'style':'natural','width':width,'height':height,'steps':12,
               'seed':str(seed),'checkpoint':'builtin:qwen-image-2.1','reference':reference,
               'prompt':prompt.strip(),'negative':'oversized details, distorted product, legible logos, watermark'}
    if mode=='animate':
        payload.update(duration=2,steps=14,width=640,height=384)
    record = {'design':design,'mode':mode,'seed':seed,'status':'submitting'}
    records.append(record)
    save(records)
    try:
        job = api('/api/jobs',payload,timeout=46)
    except HTTPError as error:
        if error.code<500:
            record['status']='failed'
            save(records)
        return {'message':f'Stillroom returned HTTP {error.code}.','project_media':summarize(records)}
    except OSError:
        return {'message':'Render submission was not confirmed. Check project status before creating again.','project_media':summarize(records)}
    if not MEDIA_ID.fullmatch(job.get('id','')):
        return {'message':'Render submission was not confirmed.','project_media':summarize(records)}
    record.update(id=job['id'],status=job['status'])
    if photo_id is not None:
        record['pexels_photo'] = photo_id
    save(records)
    if photo_id is not None and job['status'] in ('queued','running','complete'):
        pexels.record_use(photo_id)
    return {'project_media':summarize(records)}
