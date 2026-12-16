"""Post-primary reference score and replay. Not used by solver."""
import collections,math,operator,itertools,json,time
from fractions import Fraction
from pathlib import Path
from psolve import mission as M,mission_engine as E,residual_unified as U,construct_unified as C,open_growth as O,growth as G
ROOT=Path(__file__).resolve().parents[1]
OPS=dict(add=operator.add,sub=operator.sub,mul=operator.mul,neg=operator.neg,abs=abs,
 lt=operator.lt,le=operator.le,eq=operator.eq,ne=operator.ne,eq_i=operator.eq,eq_b=operator.eq,
 not_=operator.not_,pow=operator.pow,mod=operator.mod,floordiv=operator.floordiv,
 index=operator.getitem,tuple=lambda *v:tuple(v),pair=lambda x,y:(x,y),first=lambda x:x[0],second=lambda x:x[1],
 if_i=lambda p,x,y:x if p else y,if_b=lambda p,x,y:x if p else y)
OPS.update({'not':operator.not_,'and':lambda *a:all(a),'or':lambda *a:any(a),'if':lambda p,x,y:x if p else y})
def literal(d):return tuple(literal(x) for x in d[1]) if d[0]=='tuple' else d[1]
def term(d,env):
 k,o,a=d
 if o=='const':return literal(a[0])
 if o=='var':return env[literal(a[0])]
 return OPS[o](*(term(x,env) for x in a))
def program(p,row,defs):
 tag,k,*a=p
 if tag=='arg':return row[k]
 if tag=='const':return G.decode_data(a[0])
 v=tuple(program(x,row,defs) for x in a)
 return program(defs[k]['body'],v,defs) if tag=='call' else OPS[k](*v)
def construction(d,r):
 c=r['certificate'];rows=list(itertools.product(*(tuple(G.decode_data(v) for v in i['values']) for i in d['inputs'])))
 keys=['x'+str(i) for i in range(len(d['inputs']))]
 if c['kind'] in ('construction_obstruction_v185','v180_global_obstruction'):
  a,b,z=zip(*(tuple(term(d[k],dict(zip(keys,row))) for k in ('antecedent','alternative','conclusion')) for row in rows))
  assert any((x or y) and not v for x,y,v in zip(a,b,z)) or sum(v and not x for x,v in zip(a,z))<2
  return len(rows)
 defs={q['name']:q for q in c['definitions']}
 vals=[program(c['program'],row,defs) for row in rows]
 if 'condition' in d:
  assert all(G.typed(v,d['output']) and term(d['condition'],dict(zip(keys,row),result=v)) is True for row,v in zip(rows,vals))
 else:
  a,b,z=zip(*(tuple(term(d[k],dict(zip(keys,row))) for k in ('antecedent','alternative','conclusion')) for row in rows))
  assert all(type(v) is bool and (not x or v) and (not(v or y) or q) for x,y,q,v in zip(a,b,z,vals))
  assert any(v and not x for x,v in zip(a,vals)) and any(q and not v for q,v in zip(z,vals))
 return len(rows)
def match(x,y):
 if type(y) is bool:return type(x) is bool and x==y
 if type(x) is bool or x is None:return False
 try:return Fraction(str(x))==Fraction(str(y))
 except Exception:return x==y
def main():
 refs=E.read(ROOT/'cases/references.json');rows=[];a=collections.defaultdict(collections.Counter)
 for j in E.read(ROOT/'cases/jobs.json'):
  d=M.normalize(E.read(ROOT/j['input']))
  for mode in j['modes']:
   out=ROOT/'results'/j['cohort']/mode/j['id'];p=E.read(out/'process.json');r=E.read(out/'answer.json') if (out/'answer.json').exists() else {}
   status=r.get('status','process_failure');verified=r.get('verified',False);ok=False;checked=False;reason=None;truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'))
   try:
    if r:assert r['task_digest']==M.digest(d)
    if verified:
     rec=next(q for q in r['attempts'] if q.get('route')==r['chosen'] and q.get('verified'))
     if d['kind']=='construct':
      checked=construction(d,rec);ok=True
      if r['chosen']=='v184':O.verify(M.cut(d),rec['certificate'])
      else:C.verify(d,rec['certificate'])
     elif r['chosen']=='residual':
      v=U.verify(d,rec['certificate'],time.monotonic()+20);assert E.norm(v)==r['answer'];checked=True
     elif r['chosen']=='inherited':
      assert E.replay_old(d,rec['legacy'],time.monotonic()+20);checked=True
    if d['kind']=='evaluate':
     truth=refs[j['cohort']][j['id']]['answer']
     ok=match(r.get('answer'),truth) and status in ('certified_exact','legacy_exact_claim','inherited_certified_claim')
    else:truth=j.get('expected')
    if j.get('expected')=='obstruction':ok=ok and status=='certified_obstruction'
    if j.get('expected')=='construction':ok=ok and status in ('certified_cut','certified_construction')
   except Exception as ex:reason=repr(ex);ok=False;checked=False
   row=dict(cohort=j['cohort'],id=j['id'],mode=mode,status=status,verified=verified,checked=bool(checked),correct=bool(ok),answer=r.get('answer'),reference=truth,chosen=r.get('chosen'),wall=p['wall'],cpu=p['cpu'],paid=sum(q.get('total_paid',0) for q in r.get('attempts',[])),named=len((r.get('certificate') or {}).get('definitions',[])),reason=reason,watchdog=p['watchdog'],exit=p['exit'])
   E.dump(out/'replay.json',row);rows.append(row);g=a[j['cohort']+'/'+mode];g['total']+=1;g['correct']+=ok;g['verified_correct']+=bool(ok and checked);g['replay_errors']+=bool(reason);g['wrong_claim']+=bool(not ok and (verified or status in ('legacy_exact_claim','inherited_certified_claim')));g['paid']+=row['paid'];g['wall']+=p['wall'];g['cpu']+=p['cpu'];g['named']+=bool(row['named'])
   print(row['cohort'],row['id'],mode,status,row['correct'],row['checked'],reason,flush=True)
 E.dump(ROOT/'summary.json',dict(aggregates=a,rows=rows));print(json.dumps(a,indent=1))
if __name__=='__main__':main()
