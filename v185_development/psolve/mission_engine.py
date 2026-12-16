"""V185 mission engine, one entry and one evidence boundary.
The controller treats solver capabilities and past returns as named data.
All eligible routes remain available; no per-problem hint or answer oracle.
"""
import argparse,collections,json,math,os,signal,subprocess,sys,tempfile,time
from pathlib import Path
from . import mission as M,reasoning as R,terms as T,residual_unified as U,construct_unified as C,open_growth as O
CAPABILITIES={
'evaluate':('residual','inherited'),
'construct':('construct-empty','construct-reuse'),
'outside':()}
OBJECTS={
'residual':dict(type='capability',definition='Symbolic residual transition DAG from literal terms; replay before exact admission',input='evaluate',output='checked scalar'),
'inherited':dict(type='capability',definition='V177/V176 general entry: searched state programs, checked modular quotient, projection, rational witness and legacy claims',input='evaluate',output='evidence'),
'construct-empty':dict(type='capability',definition='Open typed construction, adaptive work allocation, no existing definitions',input='construct',output='checked construction'),
'construct-reuse':dict(type='capability',definition='Same open construction with the frozen typed object catalogue',input='construct',output='checked construction')}
def dump(p,v):Path(p).write_text(json.dumps(v,indent=1,sort_keys=True,default=str)+'\n',encoding='utf-8')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def norm(v):
    from fractions import Fraction
    return int(v) if isinstance(v,Fraction) and v.denominator==1 else str(v) if isinstance(v,Fraction) else v
def features(d):
    c=collections.Counter({'question:'+d['kind']:1})
    ts=[d['term']] if d['kind']=='evaluate' else [d[k] for k in ('condition','antecedent','alternative','conclusion') if k in d]
    for data in ts:
        for u in T.walk(R.decode(data)):c['term:'+u.op]+=1
    return dict(c)
def similarity(a,b):
    ks=set(a)|set(b)
    return sum(min(a.get(k,0),b.get(k,0)) for k in ks)/max(1,sum(max(a.get(k,0),b.get(k,0)) for k in ks))
def weights(d,policy,routes):
    feat=features(d);w={}
    for route in routes:
        # Same formula and prior for every capability. No feature shortlist.
        attempts=1.;gain=.5;work=1.
        for r in policy.get('observations',[]):
            if r['route']!=route:continue
            z=similarity(feat,r['features']);attempts+=z;gain+=z*r['verified'];work+=z*max(0.,r['elapsed'])
        w[route]=gain/work
    return w
def replay_old(d,r,deadline):
    """Recheck independently callable inherited proof objects. Preserve legacy
    claims as such. Not all historical proof types are portable here."""
    from . import autonomous as A,residual_count as F,additive_states as B,real_witness as W,projection as P
    if r.get('evidence_status')!='certified_exact':return None
    for n in (r.get('search_route',{}),r.get('native_route',{})):
        if n.get('status')!='checked' or not n.get('verified',{}).get('exact'):continue
        c=n.get('certificate');route=n.get('route')
        if not c:continue
        dd=c.get('descriptor')
        if dd is not None and dd!=P.descriptor(R.decode(d['term']),d['parameters']):raise ValueError('foreign legacy descriptor')
        if route in ('finite_direct','proved_residue_quotient','searched_clique_cover','ordered_recursive','synthesized_state_program_v1'):v=A.verify(c,deadline)
        elif route=='residual':v=F.verify(c,deadline)
        elif route=='additive':v=B.verify(c,deadline)
        elif route=='real_witness':v=W.verify(c)
        elif route in ('projection_count','projection_checkpoint','maximum'):
            # Original route already verified at construction. Full independent
            # replay not uniform across historical bound proof representations.
            continue
        else:continue
        if type(v) is not type(r['answer']) and not (type(v) is int and type(r['answer']) is str):raise ValueError('legacy result type mismatch')
        if norm(v)!=r['answer']:raise ValueError('legacy result mismatch')
        return dict(route=route,answer=norm(v))
    return None
def worker(d,route,seconds,cap,cat):
    start=time.monotonic();deadline=start+seconds
    if route=='residual':
        r=U.derive(d,cap//2,deadline)
        if r['status']=='certified_exact':
            v=U.verify(d,r['certificate'],deadline)
            r.update(answer=norm(v),verified=True,replay_paid=r['paid'],total_paid=2*r['paid'])
        else:r.update(verified=False,total_paid=r['paid'])
    elif route=='inherited':
        from . import run
        with tempfile.TemporaryDirectory(prefix='v185-term-') as tmp:
            path=Path(tmp)/'literal.py';M.write_safe_legacy(d,path)
            old,trace=run.solve(str(path),max(.02,seconds*.85),str(Path(tmp)/'legacy_library.json'),0,'full')
            # Preserve original inherited proof/evidence; never upgrade a guess.
            r=dict(status=old.get('evidence_status','no_result'),answer=old.get('answer'),candidate=old.get('candidate'),interval=old.get('interval'),legacy=old,trace=trace,verified=False)
            if r['status']=='certified_exact':
                try:rep=replay_old(d,old,deadline)
                except Exception as ex:rep=None;r['replay_error']=repr(ex)
                if rep:r.update(verified=True,replay=rep)
                else:r['status']='inherited_certified_claim'
    elif route in ('construct-empty','construct-reuse'):
        r=C.solve(d,cap,seconds,cat if route=='construct-reuse' else O.empty())
        r['verified']=r['status'] in ('certified_construction','certified_obstruction')
        if r['verified']:r['verification']=C.verify(d,r['certificate'])
        r['total_paid']=r['paid']
    elif route=='v184':
        if 'condition' in d:return dict(status='outside',verified=False,reason='V184 cut control does not support design',elapsed=time.monotonic()-start)
        r=O.solve(M.cut(d),'v184-obligation',cap,seconds,O.empty())
        r['verified']=r['status'] in ('certified_cut','certified_obstruction');r['total_paid']=r['paid']
    else:raise ValueError('foreign capability')
    r.update(route=route,elapsed=time.monotonic()-start);return r
def invoke(d,route,seconds,cap,cat):
    start=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='v185-worker-') as tmp:
        p=Path(tmp);dump(p/'in.json',d);dump(p/'knowledge.json',cat)
        cmd=[sys.executable,'-m','psolve.mission_engine','--worker',str(p/'in.json'),'--route',route,'--seconds',str(max(.001,seconds)),'--cap',str(cap),'--knowledge',str(p/'knowledge.json'),'--out',str(p/'out.json')]
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
        with (p/'stdout').open('w') as so,(p/'stderr').open('w') as se:
            child=subprocess.Popen(cmd,stdout=so,stderr=se,env=env,start_new_session=(os.name=='posix'))
            try:rc=child.wait(timeout=max(.001,seconds+.15))
            except subprocess.TimeoutExpired:
                if os.name=='posix':os.killpg(child.pid,signal.SIGKILL)
                else:child.kill()
                child.wait();rc=-1
        r=read(p/'out.json') if (p/'out.json').exists() and rc==0 else dict(status='timeout' if rc==-1 else 'process_failure',verified=False,reason='worker exit '+str(rc),stdout=(p/'stdout').read_text(errors='replace')[-2000:],stderr=(p/'stderr').read_text(errors='replace')[-2000:])
    r.update(route=route,wall=time.monotonic()-start);return r
def solve(d,seconds=6,cap=300000,policy=None,cat=None,mode='integrated'):
    start=time.monotonic();deadline=start+seconds;d=M.normalize(d);policy=policy or {};cat=cat or O.empty()
    if d['kind']=='outside':return dict(status='outside',reason=d['reason'],verified=False,attempts=[],task_digest=M.digest(d))
    routes=CAPABILITIES[d['kind']] if mode=='integrated' else (mode,)
    w=weights(d,policy,routes);pending=sorted(routes,key=lambda k:(-w[k],k));attempts=[];chosen=None
    for i,k in enumerate(pending):
        remaining=deadline-time.monotonic()
        if remaining<=.02:break
        # Remaining wall split by learned returns; an early failure releases
        # its unused resources. Explicit external cap only, no route exclusion.
        alloc=remaining*w[k]/sum(w[j] for j in pending[i:])
        used=sum(a.get('total_paid',0) for a in attempts)
        limit=max(0,int((cap-used)*w[k]/sum(w[j] for j in pending[i:]))) if d['kind']=='construct' else cap
        if limit<1:break
        r=invoke(d,k,alloc,limit,cat);r['allocated_seconds']=alloc;attempts.append(r)
        if r.get('verified'):chosen=r;break
        if chosen is None or r.get('answer') is not None:chosen=r
    chosen=chosen or dict(status='unresolved',verified=False,reason='global deadline/work cap')
    return dict(task_digest=M.digest(d),status=chosen['status'],verified=chosen.get('verified',False),
        answer=chosen.get('answer'),chosen=chosen.get('route'),certificate=chosen.get('certificate'),candidate=chosen.get('candidate'),
        attempts=attempts,weights=w,elapsed=time.monotonic()-start,cap=cap,mode=mode,features=features(d))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input',nargs='?');ap.add_argument('--worker');ap.add_argument('--route',default='integrated');ap.add_argument('--seconds',type=float,default=6);ap.add_argument('--cap',type=int,default=300000);ap.add_argument('--knowledge');ap.add_argument('--policy');ap.add_argument('--out',required=True)
    a=ap.parse_args();cat=read(a.knowledge) if a.knowledge else O.empty()
    if a.worker:
        # Bound catastrophic allocation/huge literal exponent in native workers.
        if os.name=='posix':
            import resource
            limit=2*1024**3
            resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
        d=M.normalize(read(a.worker))
        try:r=worker(d,a.route,a.seconds,a.cap,cat)
        except Exception as ex:r=dict(status='process_failure',verified=False,reason=repr(ex))
    else:r=solve(read(a.input),a.seconds,a.cap,read(a.policy) if a.policy else {},cat,a.route)
    dump(a.out,r)
if __name__=='__main__':main()
