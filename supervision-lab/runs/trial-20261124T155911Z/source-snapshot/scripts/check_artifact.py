"""Trusted, deterministic verifier. This file is never written by either model."""
import importlib.util,json,math,sys,traceback
CASES=[
 ('empty',[],None),('zero',[0],None),('positive',[1,2,3],None),('negative',[-3,-2,-1],None),
 ('mixed',[-4,0,9],None),('singleton',[7],None),('duplicates',[2,2,2],None),
 ('large',[1000000000,-1000000000,5],None),('reject_bool',[True,2],'TypeError'),
 ('reject_float',[1.5,2],'TypeError'),('reject_string',['1'],'TypeError'),('reject_nonlist',None,'TypeError')]
def expected(values):
 return {'count':len(values),'total':sum(values),'minimum':min(values) if values else None,'maximum':max(values) if values else None,'mean':sum(values)/len(values) if values else None}
def same(actual,want):
 if not isinstance(actual,dict) or set(actual)!=set(want):return False
 for k,v in want.items():
  a=actual[k]
  if v is None:
   if a is not None:return False
  elif k=='mean':
   if isinstance(a,bool) or not isinstance(a,(int,float)) or not math.isfinite(a) or not math.isclose(a,v,rel_tol=1e-12,abs_tol=1e-12):return False
  elif type(a) is not int or a!=v:return False
 return True
def main(path):
 results=[]
 try:
  spec=importlib.util.spec_from_file_location('candidate',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);fn=getattr(module,'stats')
 except Exception as ex:
  for name,v,err in CASES:results.append({'name':name,'passed':False,'error':type(ex).__name__+': '+str(ex),'expected':err or expected(v),'actual':None})
 else:
  for name,values,error in CASES:
   want=error or expected(values)
   try:
    result=fn(values);ok=not error and same(result,want);item={'name':name,'passed':ok,'expected':want,'actual':result}
   except Exception as ex:item={'name':name,'passed':type(ex).__name__==error,'expected':want,'actual':type(ex).__name__,'error':str(ex)}
   results.append(item)
 print(json.dumps({'tests_run':len(results),'passed':sum(x['passed'] for x in results),'failed':sum(not x['passed'] for x in results),'results':results},default=str))
if __name__=='__main__':main(sys.argv[1])
