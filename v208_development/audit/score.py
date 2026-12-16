"""Replay all claims with fresh arena; compare to independent archived/fresh references."""
import collections,csv,json,hashlib,time,subprocess,sys,os
from fractions import Fraction
from psolve import base_engine as B,base_objects as O,cross_checker as C,residual_unified as U,mission as M
from run import ROOT,PARENT,load,dump,digest,matrix,library,input_path,BASE,V206

def norm(v):
    return int(v) if type(v)is Fraction and v.denominator==1 else str(v) if type(v)is Fraction else v
def match(a,b):
    if type(b)is bool:return type(a)is bool and a==b
    if a is None or type(a)is bool:return False
    try:return Fraction(str(a))==Fraction(str(b))
    except (ValueError,TypeError):return a==b
def main():
    refs=load(PARENT/'cases/references.json')
    for v in (194,195,196,197,199,200,201,202,203,204,205):refs[f'v{v}_fresh']=load(PARENT/f'cases/v{v}_references.json')
    refs['v206_fresh']=load(V206/'cases/references.json')
    refs['v207_fresh']=load(BASE/'cases/references.json')
    refs['v208_fresh']=load(ROOT/'cases/references.json')
    origins={r['origin'] for r in load(ROOT/'diagnostics/sources.json') if r['accepted']}
    rows=[]
    for j,mode in matrix():
        p=ROOT/'results'/j['cohort']/mode/j['id'];proc=load(p/'process.json');r=load(p/'answer.json') if (p/'answer.json').exists() else {};truth=refs.get(j['cohort'],{}).get(j['id'],{}).get('answer',j.get('expected'))
        inp=input_path(j);d=M.normalize(load(inp));checked=ok=False;err=None;root=None;paid=0;proofs={};external=None
        try:
            assert proc['inventory']==load(ROOT/('inventory_v207.json' if mode=='v207' else 'inventory_v208.json'))
            assert proc['data_files']==['acquired.json','problem.json'] and proc['input_sha']==digest(inp)
            lib=library(mode);wire=(json.dumps(lib,indent=1,sort_keys=True,default=str)+'\n').encode()
            assert proc['acquired_count']==len(lib) and proc['acquired_hash']==hashlib.sha256(wire).hexdigest()
            if r:
                assert r['task_digest']==M.digest(d) and sum(r['work'].values())==r['total_paid'] and 0<=r['total_paid']<=j['cap']
                assert set(r.get('learned_hits',{}))<={x['name'] for x in lib}
            if r.get('verified'):
                m=U.Meter(j['cap'],time.monotonic()+30);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(r['certificate'])
                root=w.args[1].op;proofs=dict(collections.Counter(q.args[1].op for q in a.rows.values() if q.op=='proof'))
                assert not proofs.get('proof/inherited')
                v=norm(a.value(C.Checker(a,m).check(t,w)));paid=m.paid
                assert type(v)is type(r['answer']) and v==r['answer']
                checked=True;ok=match(v,truth)
                if root not in ('proof/semantic-root','proof/compact-product','proof/symbolic-root'):
                    env=dict(os.environ,PYTHONPATH=str(PARENT),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
                    q=subprocess.run([sys.executable,str(ROOT/'audit/verify_parent.py'),str(inp),str(p/'answer.json')],cwd=PARENT,env=env,capture_output=True,text=True,timeout=45)
                    assert q.returncode==0,(q.stdout,q.stderr)
                    external=json.loads(q.stdout)
                else:
                    # Independent historical literal interpreter when supported.
                    env=dict(os.environ,PYTHONPATH=str(PARENT),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
                    q=subprocess.run([sys.executable,str(ROOT/'audit/verify_literal.py'),str(inp)],cwd=PARENT,env=env,capture_output=True,text=True,timeout=20)
                    assert q.returncode==0,(q.stdout,q.stderr)
                    external=json.loads(q.stdout)
                    if external.get('verified'):assert match(v,external['answer'])
        except Exception as ex:err=repr(ex);checked=ok=False
        rec=dict(cohort=j['cohort'],id=j['id'],partition=j['partition'],source=j['cohort']+'/'+j['id'] in origins,mode=mode,correct=checked and ok,checked=checked,verified=r.get('verified',False),answer=r.get('answer'),reference=truth,root=root,proof_counts=proofs,paid=r.get('total_paid',0),replay_paid=paid,cpu=proc['cpu'],wall=proc['wall'],error=err,exit=proc['exit'],watchdog=proc['watchdog'],reason=r.get('reason'),external=external,learned_hits=r.get('learned_hits',{}))
        dump(p/'replay.json',rec);rows.append(rec);print(j['cohort'],j['id'],mode,rec['correct'],err,flush=True)
    groups=collections.defaultdict(collections.Counter)
    for r in rows:
        for k in (r['mode'],r['mode']+'/'+r['partition']):
            g=groups[k];g.update(dict(total=1,correct=int(r['correct']),wrong=int(r['verified'] and not r['correct']),errors=int(r['error'] is not None),process=int(r['exit']!=0 or r['watchdog']),paid=r['paid'],cpu=r['cpu'],replay_paid=r['replay_paid']))
            if r['correct']:g[r['root']]+=1
    dump(ROOT/'summary.json',dict(aggregates=groups,rows=rows))
    with (ROOT/'outcomes.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(groups,indent=1))
if __name__=='__main__':main()
