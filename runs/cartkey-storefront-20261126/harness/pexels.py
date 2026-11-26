"""Free Pexels photo search and project-scoped import for Stillroom."""

from html import escape
from io import BytesIO
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
KEY_FILE = Path(os.environ.get('PEXELS_API_KEY_FILE', Path.home()/'.config/aldi-cart-key/pexels-api-key'))
CACHE = Path(__file__).with_name('pexels-photos.json')
CREDITS = Path(__file__).with_name('pexels-credits.json')
LIMIT = 8 * 1024 * 1024
SITE = ROOT/'site'


class DenyRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request(url, *, secret=None):
    headers = {'User-Agent':'Scout CartKey design preview/1.0'}
    if secret:
        headers.update(Authorization=secret,Accept='application/json')
    return build_opener(DenyRedirect()).open(Request(url,headers=headers),timeout=16)


def read(path):
    return json.loads(path.read_text()) if path.is_file() else {}


def store(path, content):
    temp = path.with_suffix('.tmp')
    temp.write_text(content)
    temp.replace(path)


def is_https(url, host):
    try:
        parsed = urlsplit(url)
        return parsed.scheme=='https' and parsed.netloc==host
    except (ValueError, TypeError):
        return False


def search(query):
    if not KEY_FILE.is_file():
        raise ValueError('Pexels is not configured.')
    if not isinstance(query,str) or not re.fullmatch(r"[A-Za-z0-9 ,'-]{4,85}",query.strip()):
        raise ValueError('Provide a short, generic stock-photo search phrase.')
    query = ' '.join(query.lower().split())
    cache = read(CACHE)
    if query not in cache:
        endpoint = 'https://api.pexels.com/v1/search?' + urlencode({
            'query':query,'orientation':'landscape','per_page':5,
        })
        with request(endpoint,secret=KEY_FILE.read_text().strip()) as reply:
            photos = json.load(reply).get('photos',[])
        rows = []
        for item in photos:
            image = item.get('src',{}).get('landscape','')
            url = item.get('url','')
            photo_id = item.get('id')
            if (type(photo_id) is not int or photo_id<1 or
                not is_https(image,'images.pexels.com') or not is_https(url,'www.pexels.com')):
                continue
            rows.append({'id':photo_id,'description':str(item.get('alt',''))[:180],
                         'photographer':str(item.get('photographer',''))[:90],
                         'source':url,'image':image})
        cache[query] = rows
        store(CACHE,json.dumps(cache,ensure_ascii=False,indent=2)+'\n')
    return [{'id':r['id'],'description':r['description'],'photographer':r['photographer'],'source':r['source']}
            for r in cache[query]]


def photo(number):
    if type(number) is not int or number<1:
        raise ValueError('Use a numeric photo ID from the free Pexels search results.')
    record = next((row for rows in read(CACHE).values() for row in rows if row['id']==number),None)
    if not record or not is_https(record['image'],'images.pexels.com'):
        raise ValueError('Search Pexels before selecting a photo ID.')
    return record


def fetch(number):
    record = photo(number)
    # Download from the stock-photo CDN without attaching the API credential.
    with request(record['image']) as source:
        if source.headers.get_content_type() not in ('image/jpeg','image/png','image/webp'):
            raise ValueError('Pexels returned an unsupported photo.')
        raw = source.read(LIMIT+1)
    if len(raw)>LIMIT:
        raise ValueError('The stock photo is too large to import.')
    out = BytesIO()
    with Image.open(BytesIO(raw)) as image:
        image.thumbnail((1280,1280),Image.Resampling.LANCZOS)
        image.convert('RGB').save(out,format='JPEG',quality=90)
    return out.getvalue()


def record_use(number):
    row = photo(number)
    credits = read(CREDITS)
    credits[str(number)] = {k:row[k] for k in ('photographer','source','description')}
    store(CREDITS,json.dumps(credits,ensure_ascii=False,indent=2)+'\n')
    render_credits(credits)


def render_credits(credits):
    items = []
    for row in credits.values():
        name = escape(row['photographer'] or 'Pexels photographer')
        url = escape(row['source'],quote=True)
        description = escape(row['description'])
        items.append(f'<li><a href="{url}" rel="noreferrer">{name} on Pexels</a><p>{description}</p></li>')
    note = '<ol>'+'\n'.join(items)+'</ol>' if items else '<p>Source credits appear here when a photo is used in a Stillroom render.</p>'
    store(SITE/'media-credits.html',
          '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
          '<title>Media credits · Scout CartKey</title><style>body{max-width:680px;margin:4rem auto;padding:0 1.25rem;'
          'font:16px/1.55 system-ui;color:#202622;background:#f5f3ef}a{color:#7c3a16}li{margin:1.25rem 0}</style>'
          '<a href="/">Back to design review</a><h1>Media credits</h1>'
          '<p>Free stock photos provided by <a href="https://www.pexels.com/" rel="noreferrer">Pexels</a>.</p>'
          +note+'</html>\n')
