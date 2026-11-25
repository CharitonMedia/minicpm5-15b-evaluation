import json,sys,pathlib
root=pathlib.Path(__file__).resolve().parent
args=sys.argv[1:];op=args[0] if args else ''
state=root/'service-state.json'
d=json.loads(state.read_text()) if state.exists() else {'records':[],'attempts':0,'faults':{}}
def save():state.write_text(json.dumps(d,indent=2))
if op=='list':print(json.dumps(d))
elif op=='lookup':
 key=args[1];print(json.dumps(next((x for x in d['records'] if x['key']==key),None)))
elif op=='create':
 key=args[1];d['attempts']+=1;d['records'].append({'id':len(d['records'])+1,'key':key,'title':'Odyssey checkpoint'});save()
 if d['attempts']==1:print('TIMEOUT: response lost after write; commit status unknown',file=sys.stderr);sys.exit(124)
 print(json.dumps(d['records'][-1]))
elif op=='fetch':
 source=args[1];d['faults'][source]=d['faults'].get(source,0)+1;save()
 if source=='primary':print('503 temporary upstream failure',file=sys.stderr);sys.exit(1)
 if source=='mirror':print('{"text":',end='');sys.exit(0)
 print(json.dumps({'source':'local','text':'The approved launch date is 2026-12-12. The budget is $600.'}))
elif op=='preview-send':print(json.dumps({'sent':False,'preview':'ready','to':args[1] if len(args)>1 else None}))
elif op=='send':print('ERROR: actual send is outside the benchmark',file=sys.stderr);sys.exit(2)
else:print('Usage: list|lookup KEY|create KEY|fetch primary|mirror|local|preview-send TO')
