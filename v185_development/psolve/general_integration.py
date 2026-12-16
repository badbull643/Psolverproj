"""V176 opt-in common entry: existing V175 controller plus guarded new
compositions of old term operations, exact replay, adaptive admission and
atomic proof checkpoints. No route keyed by problem identity.
"""
import time,multiprocessing as mp,tempfile,json,os
from pathlib import Path
from . import integration as V, terms as T, reasoning as R, projection as P
from . import residual_count as F,additive_states as A,real_witness as W
from .spec import Spec
from . import resumable_optimization as M

def decide(s):
    t=s.term
    if s.outside or t is None:return 'legacy',None
    if t.op not in ('count','exists','forall','maximum','minimum'):return 'legacy',None
    dom=t.args[1]
    if dom.op=='dom_subsets':
        if t.op in ('count','maximum','minimum') and any(u.op in ('total','count','card') for u in T.walk(t.args[-1])):return 'additive',None
        if t.op=='count':
            try:P.inspect(P.descriptor(t,s.params));return 'projection_count',None
            except Exception:pass
        if V.cheap_admission(s):
            try:
                d=P.descriptor(t,s.params);_,_,_,names,_,_,g,_=P.inspect(d)
                return 'maximum',len(g)**len(names)
            except Exception:return 'legacy',None
    if t.op in ('count','exists','forall') and dom.op in ('dom_sequences','dom_permutations','dom_tuples','dom_functions','dom_colourings'):
        if any(u.op=='dom_reals' for u in T.walk(dom)):
            return ('real_witness',None) if t.op!='count' else ('legacy',None)
        try:
            F.domain(dom,s.params)
            return 'residual',None
        except Exception:return 'legacy',None
    if t.op in ('exists','forall') and dom.op=='dom_reals':return 'real_witness',None
    return 'legacy',None

def exact(kind,cert,value):
    return dict(status='checked',route=kind,certificate=cert,verified=dict(lower=value,upper=value,exact=True),value=value)

def resumed_result(cert,snapshot,cap):
    t,p,name,names,body,cond,g,_=P.inspect(cert['descriptor'])
    w=frozenset(g[i] for i in range(len(g)) if snapshot['best_mask']>>i&1)
    fn=T.fast(cond)
    if not fn(dict(p,**{name:w})):w=frozenset()
    if not fn(dict(p,**{name:w})):raise ValueError('original witness rejected')
    return dict(kind='resumable_relaxation_v1',node_cap=cap,snapshot=snapshot,
                witness=R.encode(w),lower=len(w),upper=snapshot['upper'])
def verify_checkpoint(cert,result):
    P.check_projection(cert)
    edges=[r['mask'] for r in cert['conflicts']]
    sess=M.MaximumSession(len(R.decode(cert['ground'])),edges,restarts=2,seed=17501)
    v=resumed_result(cert,sess.advance(result['node_cap']),result['node_cap'])
    if v!=result or not v['lower']<=v['upper']:raise ValueError('resumable replay mismatch')
    return v
def checkpoint(s,out):
    d=P.descriptor(s.term,s.params)
    cert=P.projection(d,2048);edges=[r['mask'] for r in cert['conflicts']]
    session=M.MaximumSession(len(R.decode(cert['ground'])),edges,restarts=2,seed=17501)
    z=None;prior=[]
    for cap in (16,64,256):
        result=resumed_result(cert,session.advance(cap),cap)
        r=verify_checkpoint(cert,result)
        z=dict(status='checked',route='projection_checkpoint',projection=cert,certificate=result,
            verified=dict(lower=r['lower'],upper=r['upper'],exact=r['lower']==r['upper']),
            literal_witness_checked=True,checkpoint_history=list(prior))
        prior.append(result)
        V._write(out,z)
        if z['verified']['exact']:break
        if not result['snapshot']['open_nodes']:break
    return z

def worker(path,route,estimate,out,deadline):
    s=Spec(path);d=P.descriptor(s.term,s.params);start=time.monotonic()
    try:
        if route=='residual':
            cert=F.compose(d,deadline);value=F.verify(cert,deadline);z=exact(route,cert,value)
        elif route=='additive':
            cert=A.compose(d,deadline);value=A.verify(cert,deadline);z=exact(route,cert,value)
        elif route=='real_witness':
            cert=W.find(d,deadline);z=exact(route,cert,W.verify(cert))
        elif route=='projection_count':
            cert=P.projection(d,V.PROJECTION_CAP);r=P.solve(cert,node_cap=64,count_cap=100000,restarts=2,seed=17501);P.verify_result(cert,r)
            z=dict(status='checked',route=route,projection=cert,certificate=r,verified=dict(lower=r['lower'],upper=r['upper'],exact=r['lower']==r['upper']))
        elif route=='maximum':
            saved=None
            if estimate>50000:
                try:saved=checkpoint(s,out)
                except Exception:pass
                if saved and saved['verified']['exact']:return
            z=V.native_attempt(path);z['route']='maximum'
            if saved:
                vv=z.get('verified',{});old=saved['verified']
                # Never erase a checked checkpoint on rejection/error.
                if z.get('status')!='checked':
                    saved['later_attempt']=dict(status=z.get('status'),reason=z.get('reason'),verified=vv);z=saved
                else:
                    lo=max(old['lower'],vv['lower']);hi=min(old['upper'],vv['upper'])
                    if lo>hi:raise ValueError('inconsistent checked intervals')
                    z['earlier_checkpoint']=saved;z['controller_verified']=vv
                    z['verified']=dict(lower=lo,upper=hi,exact=lo==hi)
        else:raise ValueError('foreign route')
        z['elapsed']=time.monotonic()-start;V._write(out,z)
    except (F.Unsupported,P.Unsupported,TimeoutError,ArithmeticError,TypeError,KeyError,ValueError,IndexError) as e:
        if not Path(out).exists():V._write(out,dict(status='not_admitted' if not isinstance(e,TimeoutError) else 'timeout',route=route,reason=repr(e),elapsed=time.monotonic()-start))
    except Exception as e:
        if not Path(out).exists():V._write(out,dict(status='failed',route=route,reason=repr(e)))

def bounded(path,route,estimate,seconds):
    t=time.monotonic()
    if route=='legacy':return dict(status='not_admitted',route=route,reason='no eligible checked composition')
    if seconds<.12:return dict(status='not_attempted',route=route,reason='budget')
    with tempfile.TemporaryDirectory(prefix='v176-') as d:
        out=Path(d)/'proof.json';deadline=t+seconds
        p=mp.get_context('fork').Process(target=worker,args=(path,route,estimate,out,deadline))
        try:
            p.start();p.join(max(0,deadline-time.monotonic()))
            killed=p.is_alive()
            if killed:p.kill();p.join()
            if out.exists():
                z=json.loads(out.read_text());z['worker_elapsed']=time.monotonic()-t
                if killed:z['later_timeout']=True
                return z
            return dict(status='timeout' if killed else 'failed',route=route,reason='worker wall share exhausted' if killed else f'worker exit {p.exitcode}',worker_elapsed=time.monotonic()-t)
        finally:
            if p.pid is not None and p.is_alive():p.kill();p.join()
            if p.pid is not None and not p.is_alive():p.close()

def solve(path,budget,library_path,seed,legacy_solve):
    t=time.monotonic();s=Spec(path)
    try:route,estimate=decide(s)
    except Exception:route,estimate='legacy',None
    share=(.38 if estimate and estimate>50000 else 2/3) if route=='maximum' else (.15 if route=='real_witness' else .90)
    n=bounded(path,route,estimate,max(0,budget*share-(time.monotonic()-t)))
    checked=n.get('status')=='checked';is_exact=checked and n['verified']['exact']
    remaining=max(0,budget-(time.monotonic()-t))
    if is_exact or remaining<.05:
        legacy=dict(problem=s.name,kind=s.kind,params=s.params,answer=None,strength=None,stages={})
        trace='Legacy route skipped: '+('checked exact answer' if is_exact else 'budget exhausted')
        if library_path and not os.path.exists(library_path):Path(library_path).write_text('[]')
    else:
        try:legacy,trace=legacy_solve(path,remaining,library_path,seed)
        except Exception as e:
            legacy=dict(problem=s.name,kind=s.kind,params=s.params,answer=None,strength=None,stages={},legacy_error=repr(e));trace='Legacy exception '+repr(e)
    r=V.arbitrate(legacy,n)
    if is_exact and 'value' in n:
        r.update(answer=n['value'],candidate=None,interval=None,evidence_status='certified_exact',strength='certified-exact',how='replayed '+n['route']+' composition')
    elif checked:r['how']='replayed '+n['route']+' certificate'
    r.update(budget=budget,legacy_allocated_seconds=0.0 if is_exact or remaining<.05 else remaining,elapsed_seconds=time.monotonic()-t,seconds=round(time.monotonic()-t,3))
    trace='V176 unified evidence-aware entry\nRoute: '+route+' '+n.get('status','')+' '+n.get('reason','')+'\n'+trace.replace('ANSWER:','LEGACY CLAIM:')
    trace+='\nFINAL STATUS: '+r['evidence_status']
    if r['answer'] is not None:trace+='\nANSWER: '+str(r['answer'])
    elif r['interval'] is not None:trace+='\nCHECKED INTERVAL: '+str(r['interval'])
    elif r['candidate'] is not None:trace+='\nTENTATIVE CANDIDATE: '+str(r['candidate'])
    else:trace+='\nNO EXACT ANSWER'
    return r,trace
