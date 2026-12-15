"""Post-run scoring; strict exact value agreement separated from evidence tags."""
import json,collections,math
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=json.loads((ROOT/'references.json').read_text()); cases=json.loads((ROOT/'cases/index.json').read_text());arms=['V171','V172','V173']
def strict(a,b):
    if type(b) is bool:return type(a) is bool and a==b
    if isinstance(a,bool) or a is None:return False
    if isinstance(b,int):
        try:return Fraction(str(a))==b
        except:return False
    return isinstance(a,str) and a.replace(' ','')==b.replace(' ','')
def load(p):return json.loads(p.read_text()) if p.exists() else {}
def row(case,arm):
    id=case['id'];d=ROOT/'results'/id/arm;v=load(d/'answer.json');p=load(d/'process.json');ref=R[id];a=v.get('answer')
    match=bool(ref['exact'] and strict(a,ref['answer']))
    status='correct' if match else 'crash' if p.get('exit_code') not in (0,None) and p.get('status')=='returned' else 'timeout' if p.get('status')=='external_timeout' else 'no_answer' if a is None else 'incorrect' if ref['exact'] else 'unverified'
    stderr=(d/'stderr.log').read_text() if (d/'stderr.log').exists() else ''
    lib=load(d/'library.json')
    tags=collections.Counter(str(x.get('level')) for x in lib if isinstance(x,dict)) if isinstance(lib,list) else {}
    return dict(id=id,domain=case['domain'],difficulty=case['difficulty'],arm=arm,answer=a,reference=ref['answer'],reference_exact=ref['exact'],strength=v.get('strength'),status=status,how=v.get('how'),wall=p.get('seconds'),cpu=p.get('cpu_user',0)+p.get('cpu_system',0),library_tags=dict(tags),stderr_last=stderr.strip().splitlines()[-1] if stderr.strip() else None)
z=[row(c,a) for c in cases for a in arms];ns=[]
for c in cases:
 id=c['id'];d=ROOT/'results'/id/'native';v=load(d/'native.json');p=load(d/'process.json')
 n=dict(id=id,domain=c['domain'],difficulty=c['difficulty'],admitted=v.get('admitted',False),reason=v.get('reason',v.get('error')),process=p.get('status'),exit_code=p.get('exit_code'),projection_seconds=v.get('projection_seconds'),vertices=v.get('vertices'),edges=v.get('edges'),reference=R[id]['answer'],arms={})
 for arm,o in v.get('arms',{}).items():
    t=o.get('verified',{})
    n['arms'][arm]=dict(lower=t.get('lower'),upper=t.get('upper'),exact=t.get('exact'),valid_ref_interval=t.get('lower')<=R[id]['answer']<=t.get('upper') if t and isinstance(R[id]['answer'],int) else None,literal_witness_checked=o.get('literal_witness_checked'),paid=o.get('paid'),cpu=o.get('cpu'),route=(o.get('incremental') or o.get('conditional') or o.get('component') or {}).get('reason'),error=o.get('error'))
 ns.append(n)
def counts(rows):return dict(collections.Counter(x['status'] for x in rows))
for a in arms:
 s=[x for x in z if x['arm']==a];print(a,counts(s),round(sum(x['cpu'] for x in s),2),'wall',round(sum(x['wall'] for x in s),2))
 print('correct strengths',collections.Counter(x['strength'] for x in s if x['status']=='correct'))
 print('incorrect strengths',collections.Counter(x['strength'] for x in s if x['status']=='incorrect'))
 for cat in ['domain','difficulty']:
    for k in dict.fromkeys(x[cat] for x in s):print(cat,k,counts([x for x in s if x[cat]==k]))
 print('lib records',collections.Counter({k:sum(x['library_tags'].get(k,0) for x in s) for k in {k for x in s for k in x['library_tags']}}))
print('per-case differences')
for c in cases:
 s=[x for x in z if x['id']==c['id']]
 if len({(str(x['answer']),x['strength'],x['status']) for x in s})>1:print(c['id'],[(x['arm'],x['answer'],x['status'],x['strength']) for x in s])
print('Native admission',collections.Counter('admitted' if x['admitted'] else x['reason'] for x in ns))
for x in ns:
 if x['admitted']:print(x['id'],x['reference'],x['arms'])
for a in arms:
 s=[x['arms'][a] for x in ns if x['admitted'] and a in x['arms']]
 print('native aggregate',a,len(s),'exact',sum(x['exact'] for x in s),'gap',sum(x['upper']-x['lower'] for x in s),'paid',sum(x['paid'] for x in s),'cpu',round(sum(x['cpu'] for x in s),3),'valid',sum(x['valid_ref_interval'] for x in s),'source witness',sum(x['literal_witness_checked'] for x in s))
(ROOT/'summary.json').write_text(json.dumps(dict(general=z,native=ns),indent=1,sort_keys=True)+'\n')
