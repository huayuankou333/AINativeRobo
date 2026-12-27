"""Aggregate documented reviews. Missing evidence means pending, never silently give full points."""
import statistics,sys,json,math,copy
from pathlib import Path
criteria='interfaces datums clearance motion handling access process fastening'.split()
weights={'form':2,'features':2,'use':2,'finish':1}
def score(data):
 def partial(text):return dict(status='PENDING',reason=text,C=None)
 if not data.get('geometry_id'):return partial('missing frozen geometry identity')
 if data.get('input_level')=='C':return dict(status='SPECIALIST_ONLY',reason='fixed shell',C=None)
 if data.get('input_level') not in ['A','B']:return partial('input_level must be A/B/C')
 checks=data.get('checks',{});required=data.get('required',[])
 if not set(criteria[:6])<=set(required) or not set(required)<=set(criteria):return partial('missing declared mandatory checks')
 for k in required:
  row=checks.get(k) or {}
  if row.get('ok') is False and row.get('evidence'):return dict(status='REJECT',reason=k,C=None)
 for k in criteria:
  row=checks.get(k) or {}
  if type(row.get('ok'))!=bool or not row.get('evidence'):return partial(k)
 a=sum(checks[k]['ok'] for k in criteria);judges=data.get('reviews',[])
 if len(judges)!=3 or len({r.get('reviewer') for r in judges if r.get('reviewer')})!=3:return partial('three different reviews needed')
 if any(r.get('geometry_id')!=data['geometry_id'] or not r.get('gray_first') for r in judges):return partial('inconsistent geometry or review order')
 median={}
 for k,w in weights.items():
  rows=[(r.get('ratings') or {}).get(k) or {} for r in judges];values=[v.get('level') for v in rows]
  if not all(v.get('evidence') for v in rows) or any(type(v)!=int or v not in (0,1,2) for v in values):return partial(k)
  if max(values)-min(values)==2:
   ruling=(data.get('arbitration') or {}).get(k) or {};person=ruling.get('reviewer');value=ruling.get('level')
   if (not person or person in {r['reviewer'] for r in judges} or not ruling.get('reason') or type(value)!=int or value not in (0,1,2)):return partial('arbitration: '+k)
   median[k]=value
  else:median[k]=statistics.median(values)
 b=sum(median[k]*w/2 for k,w in weights.items());ok=a+b>=9 and b>=5 and all(median[k]>0 for k in ('form','features','use'))
 return dict(status='ELIGIBLE_FOR_SYSTEM_TEST' if ok else 'REJECT',engineering_8=a,appearance_7=b,levels=median,C=a+b)
def tests():
 path=Path(__file__).parent/'samples';blank=dict(input_level='A',geometry_id='',required=criteria[:6],checks={k:dict(ok=None,evidence='') for k in criteria},reviews=[dict(reviewer='',geometry_id='',gray_first=False,ratings={k:dict(level=None,evidence='') for k in weights}) for _ in range(3)])
 (path/'blank.json').write_bytes(json.dumps(blank,indent=2).encode());d=copy.deepcopy(blank);d['geometry_id']='FICTIONAL_UNIT_TEST';
 for row in d['checks'].values():row.update(ok=True,evidence='synthetic input')
 for i,r in enumerate(d['reviews']):
  r.update(reviewer=f'test-{i}',geometry_id=d['geometry_id'],gray_first=True)
  for row in r['ratings'].values():row.update(level=2,evidence='synthetic input')
 samples={}
 for name in ['complete','plain','blocked','split','incomplete','fixed','different_geometry']:
  o=copy.deepcopy(d)
  if name=='plain':
   for r in o['reviews']:r['ratings']['form']['level']=0;r['ratings']['features']['level']=0
  if name=='blocked':o['checks']['motion']['ok']=False
  if name=='split':o['reviews'][0]['ratings']['form']['level']=0
  if name=='fixed':o['input_level']='C'
  if name=='incomplete':o['checks']['process']['ok']=None
  if name=='different_geometry':o['reviews'][1]['geometry_id']='another'
  samples[name]=score(o)
 assert [v['status'] for v in samples.values()]==['ELIGIBLE_FOR_SYSTEM_TEST','REJECT','REJECT','PENDING','PENDING','SPECIALIST_ONLY','PENDING']
 (path/'synthetic-regression.json').write_bytes(json.dumps(samples,indent=2).encode());print('7 synthetic rule checks OK')
if __name__=='__main__':
 if sys.argv[1]=='--test':tests()
 else:print(json.dumps(score(json.loads(Path(sys.argv[1]).read_bytes())),ensure_ascii=False,indent=2))
