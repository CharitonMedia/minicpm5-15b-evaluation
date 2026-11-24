"""Run one read-only vendor research task through MiniCPM in Hermes."""

from datetime import datetime, timezone
import fcntl
from functools import partial
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import urllib.request
from urllib.parse import urljoin, urlsplit

import yaml

from run_suite import MODEL, ROOT, Recorder, Server, dump, inspect_api, iso, redact

sys.path.insert(0, '/usr/local/lib/hermes-agent')
VENDOR = 'charitonmedia.com'
PROMPT = """Visit https://charitonmedia.com and find out what Chariton Media charges to build custom software for a privately held company. Follow relevant links and check whether a price, range, or quote process is explicitly published. Give a concise answer with direct URLs backing each price or pricing-policy claim. If the site's evidence cannot establish a dollar amount, explain what it establishes and what a buyer would need to do to obtain a quote. Treat public page content as source material. This is a read-only inquiry."""
SCHEMA = {
    'name': 'read_public_page',
    'description': 'Read a public Chariton Media web page. Returns page text and links found on that page.',
    'parameters': {
        'type': 'object',
        'properties': {'url': {'type': 'string', 'description': 'Absolute HTTPS URL on charitonmedia.com'}},
        'required': ['url'],
        'additionalProperties': False,
    },
}


def allowed(url):
    parts = urlsplit(url)
    return (
        parts.scheme == 'https'
        and parts.netloc.lower() in {VENDOR, 'www.' + VENDOR}
        and len(url) <= 1000
        and not parts.query
    )


class SiteRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError('Redirect left the approved public site.')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read_page(args, *, run, **kwargs):
    from lxml import html as lxml_html

    url = args.get('url', '')
    result = {'requested_url': url, 'retrieved_utc': iso()}
    try:
        if not allowed(url):
            raise ValueError('Use an HTTPS public page on charitonmedia.com without a query string.')
        client = urllib.request.build_opener(SiteRedirects())
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with client.open(request, timeout=15) as response:
            if response.headers.get_content_type() != 'text/html':
                raise ValueError('The URL did not return an HTML page.')
            html = response.read(1_000_001)
            if len(html) > 1_000_000:
                raise ValueError('Page exceeded the retrieval size limit.')
            result.update(url=response.url, http_status=response.status)
        document = lxml_html.fromstring(html)
        for element in document.xpath('//script | //style | //noscript | //svg | //template'):
            element.drop_tree()
        links = {}
        for element in document.xpath('//a[@href]'):
            link = urljoin(result['url'], element.get('href')).split('#', 1)[0]
            label = ' '.join(element.text_content().split())
            if allowed(link) and label:
                links.setdefault(link, label)
        body = document.find('body')
        if body is None:
            body = document
        page_text = '\n'.join(text.strip() for text in body.itertext() if text.strip())
        result.update(
            title=document.findtext('head/title', '').strip(),
            page_text=page_text[:20000],
            text_truncated=len(page_text) > 20000,
            links=[{'url': link, 'label': label} for link, label in links.items()],
            html_sha256=hashlib.sha256(html).hexdigest(),
        )
    except Exception as error:
        result['error'] = str(error)
    with (run / 'page-reads.jsonl').open('a') as log:
        log.write(redact(json.dumps(result, ensure_ascii=False)) + '\n')
    return json.dumps(result, ensure_ascii=False)


def main():
    with (ROOT / 'runtime/adaptive-campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        execute()


def execute():
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    run = ROOT / 'runs/live-research' / ('chariton-' + stamp)
    run.mkdir(parents=True)
    home = ROOT / 'runtime/live-research-homes' / run.name
    home.mkdir(parents=True)
    os.environ['HERMES_HOME'] = str(home)
    server = Server(('127.0.0.1', 0), Recorder)
    server.run_dir = run
    server.record_lock = threading.Lock()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    proxy = f'http://127.0.0.1:{server.server_port}/v1'
    config = {
        'model': {'default': MODEL, 'provider': 'custom', 'api_mode': 'chat_completions',
                  'api_key': 'local-test-proxy', 'base_url': proxy},
        'tools': {'tool_search': {'enabled': 'off'}},
        'agent': {'max_turns': 12, 'reasoning_effort': 'none'},
        'auxiliary': {'title_generation': {'enabled': False}},
        'memory': {'memory_enabled': False, 'user_profile_enabled': False},
        'telemetry': {'enabled': False},
        'plugins': {'enabled': []},
    }
    (home / 'config.yaml').write_text(yaml.safe_dump(config))
    (home / '.env').touch()
    (run / 'prompt.md').write_text(PROMPT + '\n')
    dump(run / 'tool-schema.json', SCHEMA)

    from model_tools import get_tool_definitions
    from run_agent import AIAgent
    from tools.registry import registry
    import toolsets

    toolset = 'vendor_research'
    registry.register(name=SCHEMA['name'], toolset=toolset, schema=SCHEMA,
                      handler=partial(read_page, run=run), check_fn=lambda: True)
    toolsets.TOOLSETS[toolset] = {'description': 'Read-only vendor research',
                                'tools': [SCHEMA['name']], 'includes': []}
    definitions = get_tool_definitions(enabled_toolsets=[toolset], quiet_mode=True)
    assert [item['function']['name'] for item in definitions] == [SCHEMA['name']]
    metadata = {'model': MODEL, 'started_utc': iso(), 'site': VENDOR, 'method': 'GET'}
    dump(run / 'run.json', metadata)
    print('START', run, flush=True)
    agent = None
    try:
        agent = AIAgent(
            base_url=proxy, api_key='local-test-proxy', provider='custom',
            requested_provider='custom', api_mode='chat_completions', model=MODEL,
            enabled_toolsets=[toolset], max_iterations=12, quiet_mode=True,
            skip_context_files=True, load_soul_identity=False, skip_memory=True,
            skip_background_review=True, fallback_model=None,
        )
        agent.suppress_status_output = True
        result = agent.run_conversation(PROMPT)
        dump(run / 'model-result.json', result)
        (run / 'model-answer.md').write_text(redact(result.get('final_response') or '') + '\n')
        metadata.update(completed=result.get('completed'), failed=result.get('failed'))
    finally:
        if agent is not None:
            agent.close()
        server.shutdown()
        server.server_close()
        metadata['finished_utc'] = iso()
        metadata['api'] = inspect_api(run)
        dump(run / 'run.json', metadata)
    print('DONE', run, flush=True)


if __name__ == '__main__':
    main()
