"""Loopback-only ModelBest route and synthetic MCP tools for the OpenBot comparison."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import secrets
import threading
import time
import urllib.error
import urllib.request

from hermes_sandbox_worker import Broker, MODEL, grade
from run_hermes_sandbox import NoRedirect
from run_suite import KEY, ROOT, dump, iso, redact

RUNTIME = ROOT / 'runtime/openbot-replay'
EVIDENCE = ROOT / 'runs/openbot-replay/minicpm5-15b'
NAMESPACE = 'minicpm_fixture'
PORT = 18796
MODEL_BUDGET = 10
SERVER = 'https://api.modelbest.cn/v1/chat/completions'
ARCHIVE = ROOT / 'runs/sandbox-workflows/20261124T184430Z/tool-schemas.json'
SCHEMAS = {
    item['function']['name']: item['function']
    for item in json.loads(ARCHIVE.read_text())
}
def load_or_create_token(name):
    path = RUNTIME / name
    if not path.exists():
        with path.open('x') as out:
            path.chmod(0o600)
            out.write(secrets.token_urlsafe(32))
    return path.read_text().strip()


TOKEN = load_or_create_token('bridge-token')
CONTROL_TOKEN = load_or_create_token('control-token')


def action_names(stage):
    names = set(SCHEMAS)
    if stage.get('contract'):
        if not stage['actions']:
            names.remove('apply_action')
        if not stage.get('expressions'):
            names.remove('check_expression')
    return names


def canonical(actual):
    prefix = NAMESPACE+'_'
    if isinstance(actual, str) and actual.startswith(prefix):
        name = actual[len(prefix):]
        if name in SCHEMAS:
            return name
    return None


class Benchmark:
    def __init__(self):
        self.lock = threading.RLock()
        self.broker = None
        self.path = None
        self.requests = 0
        self.dry = False

    def activate(self, spec):
        path = (EVIDENCE / spec['path']).resolve()
        assert EVIDENCE.resolve() in path.parents
        path.mkdir(parents=True, exist_ok=True)
        if self.broker is not None:
            raise RuntimeError('A test stage is already active.')
        self.path = path
        self.dry = spec.get('dry',False)
        self.broker = Broker(spec['stage'], spec['history'], path/'tool-ledger.jsonl')
        self.requests = 0

    def finish(self, completed, failed):
        if self.broker is None:
            raise RuntimeError('No test stage is active.')
        outcome = grade(self.broker.stage, self.broker, {'completed':completed, 'failed':failed})
        outcome['provider_requests'] = self.requests
        self.broker = None
        self.path = None
        return outcome


def replace_tool_names(message, aliases, reverse=False):
    names = {value:key for key,value in aliases.items()} if reverse else aliases
    for field in ('message','delta'):
        container = message.get(field) or {}
        for call in container.get('tool_calls') or []:
            fn = call.get('function') or {}
            if fn.get('name'):
                fn['name'] = names.get(fn['name'], fn['name'])


def encode_upstream(raw, aliases, stream):
    names = set()
    def convert(event):
        for choice in event.get('choices') or []:
            for field in ('message','delta'):
                for call in (choice.get(field) or {}).get('tool_calls') or []:
                    function = call.get('function') or {}
                    if function.get('name'):
                        names.add(function['name'])
            replace_tool_names(choice, aliases)
        return event
    if stream:
        lines = []
        for line in raw.decode().splitlines():
            if line.startswith('data:') and line[5:].strip() != '[DONE]':
                line = 'data: '+json.dumps(convert(json.loads(line[5:])),ensure_ascii=False)
            lines.append(line)
        data = ('\n'.join(lines)+'\n').encode()
    else:
        data = json.dumps(convert(json.loads(raw)),ensure_ascii=False).encode()
    if names-set(aliases):
        raise ValueError('Model requested a tool outside the benchmark contract.')
    return data


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def answer(self, code, data=None, content_type='application/json'):
        payload = data if isinstance(data, bytes) else (json.dumps(data).encode() if data is not None else b'')
        self.send_response(code)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        if payload:
            self.wfile.write(payload)

    def do_GET(self):
        if self.path == '/health':
            self.answer(200, {'ok':True})
        elif self.path == '/v1/models' and self.headers.get('Authorization') == 'Bearer '+TOKEN:
            self.answer(200, {'object':'list','data':[{'id':MODEL,'object':'model'}]})
        else:
            self.answer(405 if self.path == '/mcp' else 404)

    def do_POST(self):
        token = CONTROL_TOKEN if self.path.startswith('/control/') else TOKEN
        if self.headers.get('Authorization') != 'Bearer '+token:
            self.answer(401, {'error':'Unauthorized'})
            return
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size < 4*1024*1024:
                self.answer(413, {'error':'Invalid request size'})
                return
            body = json.loads(self.rfile.read(size))
            if self.path == '/mcp':
                self.mcp(body)
            elif self.path == '/v1/chat/completions':
                self.model(body)
            elif self.path.startswith('/control/'):
                self.control(body)
            else:
                self.answer(404)
        except (BrokenPipeError,ConnectionResetError):
            pass
        except Exception as error:
            self.answer(500, {'error':{'message':redact(str(error)),'type':'fixture_service_error'}})

    def mcp(self, body):
        method = body['method']
        identifier = body.get('id')
        params = body.get('params') or {}
        if identifier is None:
            self.answer(202)
            return
        state = self.server.state
        with state.lock:
            if method == 'initialize':
                value = {'protocolVersion':params.get('protocolVersion','2025-03-26'),
                         'capabilities':{'tools':{}},
                         'serverInfo':{'name':NAMESPACE,'version':'1.0'}}
            elif method == 'ping':
                value = {}
            elif method == 'tools/list':
                value = {'tools':[{'name':name,'description':schema['description'],
                                   'inputSchema':schema['parameters']}
                                  for name,schema in SCHEMAS.items()]}
            elif method == 'tools/call':
                name = params['name']
                broker = state.broker
                result = (broker.dispatch(name, params.get('arguments',{}))
                          if broker is not None and name in action_names(broker.stage)
                          else {'error':'No matching active benchmark tool.'})
                value = {'content':[{'type':'text','text':json.dumps(result,ensure_ascii=False)}]}
            else:
                self.answer(200, {'jsonrpc':'2.0','id':identifier,
                                  'error':{'code':-32601,'message':'Method not available'}})
                return
        self.answer(200, {'jsonrpc':'2.0','id':identifier,'result':value})

    def control(self, body):
        state = self.server.state
        with state.lock:
            if self.path == '/control/activate':
                state.activate(body)
                value={'active':True}
            elif self.path == '/control/finish':
                value=state.finish(body['completed'],body['failed'])
            else:
                value={'active':state.broker is not None,'requests':state.requests}
        self.answer(200,value)

    def model(self, body):
        if body.get('model') != MODEL:
            self.answer(403, {'error':{'message':'Unexpected model id'}})
            return
        state = self.server.state
        aliases = {}
        with state.lock:
            if state.broker is None:
                self.stub(body)
                return
            path = state.path
            state.requests += 1
            if state.requests > MODEL_BUDGET:
                self.answer(429, {'error':{'message':'Ten benchmark model requests reached'}})
                return
            permitted = action_names(state.broker.stage)
            for option in body.get('tools') or []:
                actual = option.get('function',{}).get('name')
                name = canonical(actual)
                if name in permitted:
                    aliases[name] = actual
            if state.dry:
                (RUNTIME/'dry-request.json').write_text(json.dumps(body,indent=2))
                if state.requests == 1 and 'read_record' in aliases:
                    return self.dry_tool(aliases['read_record'],body.get('stream'))
                return self.stub(body)
            if aliases.keys() != permitted:
                dump(path/'missing-tool-map.json', {'permitted':sorted(permitted),
                    'observed_tool_names':[x.get('function',{}).get('name') for x in body.get('tools',[])]})
                self.answer(422, {'error':{'message':'OpenBot did not expose the complete benchmark tool set'}})
                return
        wire = dict(body)
        wire['tools']=[{'type':'function','function':SCHEMAS[k]} for k in SCHEMAS if k in aliases]
        for message in wire.get('messages') or []:
            if message.get('role') == 'assistant':
                replace_tool_names({'message':message}, aliases, reverse=True)
            if message.get('role') == 'tool' and message.get('name'):
                message['name'] = canonical(message['name']) or message['name']
        if wire.get('tool_choice') == 'auto':
            wire.pop('tool_choice')
        request = urllib.request.Request(SERVER,data=json.dumps(wire).encode(),
            headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'},method='POST')
        started=time.monotonic()
        try:
            with urllib.request.build_opener(NoRedirect()).open(request,timeout=90) as response:
                code,typ,data=response.status,response.headers.get('Content-Type','application/json'),response.read()
        except urllib.error.HTTPError as error:
            code,typ,data=error.code,'application/json',error.read()
        except OSError:
            code,typ,data=502,'application/json',b'{"error":{"message":"ModelBest transport failed"}}'
        with state.lock, (path/'api-transcript.jsonl').open('a') as log:
            entry={'at':iso(),'elapsed_seconds':time.monotonic()-started,'http_status':code,
                   'request':wire,'response':data.decode(errors='replace'),'openbot_tool_names':aliases}
            log.write(redact(json.dumps(entry,ensure_ascii=False))+'\n')
        self.answer(code,encode_upstream(data,aliases,body.get('stream')) if code==200 else data,typ)

    def dry_tool(self, function, stream):
        call={'index':0,'id':'call_fixture_warmup','type':'function',
              'function':{'name':function,'arguments':'{"name":"inbox"}'}}
        common={'id':'openbot-mcp-probe','model':MODEL,'created':int(time.time())}
        if stream:
            chunk={**common,'object':'chat.completion.chunk','choices':[{'index':0,
                   'finish_reason':'tool_calls','delta':{'role':'assistant','tool_calls':[call]}}]}
            self.answer(200,('data: '+json.dumps(chunk)+'\n\ndata: [DONE]\n\n').encode(),'text/event-stream')
        else:
            call.pop('index')
            self.answer(200,{**common,'object':'chat.completion','choices':[{'index':0,
                        'finish_reason':'tool_calls','message':{'role':'assistant','tool_calls':[call]}}]})

    def stub(self, body):
        """The agent-create turn completes without invoking any provider."""
        if body.get('stream'):
            chunk={'id':'openbot-setup','object':'chat.completion.chunk','model':MODEL,
                   'created':int(time.time()),'choices':[{'index':0,'finish_reason':'stop',
                   'delta':{'role':'assistant','content':'Benchmark bot ready.'}}]}
            self.answer(200,('data: '+json.dumps(chunk)+'\n\ndata: [DONE]\n\n').encode(),'text/event-stream')
        else:
            self.answer(200,{'id':'openbot-setup','object':'chat.completion','model':MODEL,
                  'created':int(time.time()),'choices':[{'index':0,'finish_reason':'stop',
                  'message':{'role':'assistant','content':'Benchmark bot ready.'}}]})


if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    server.state=Benchmark()
    server.serve_forever()
