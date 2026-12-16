"""V175 general entry admission and conservative evidence arbitration.

The native route is not selected from problem names or expected answers.
Only the frozen literal term is inspected. A complete replay-checked
projection and checked bound proof establish a result. No legacy value
is allowed to tighten a verified interval.
"""
import json, math, multiprocessing as mp, os, tempfile, time
from pathlib import Path
from .spec import Spec
from . import terms as T, reasoning as R

# Declared, deliberately fixed initial budget policy. Work is a proxy; the
# external worker deadline also includes projection, verification and startup.
NATIVE_SHARE=2/3
WORK_CAP=192000
PROJECTION_CAP=600000
MIN_NATIVE_SECONDS=0.2
MIN_FALLBACK_SECONDS=0.05

def cheap_admission(spec):
    t=spec.term
    return bool(not spec.outside and t is not None and t.op=='maximum'
                and t.args[1].op=='dom_subsets'
                and R.same(t.args[2],T.card(t.args[0])))

def _runtime():
    from . import task_capabilities as K, task_population as Q, proof_first as PF
    class Runtime:
        term=PF.Runtime.term
        def __init__(self):
            self.cap=K.Capabilities({},{})
            self.pop=Q.Population(self.cap.handlers(),4096,2,16384)
    return Runtime()

def _policies():
    p=Path(__file__).resolve().parent/'_policies'
    return [json.loads((p/f'{k}.json').read_text()) for k in ('v166','v163')]

def _write(path,z):
    tmp=Path(str(path)+'.tmp')
    tmp.write_text(json.dumps(z,sort_keys=True,default=str))
    os.replace(tmp,path)

def native_attempt(path):
    from . import projection as P, bound_composition as B, recursive_bounds as D, costed_bounds as C, incremental_conditional as I
    z=dict(status='not_admitted')
    started=time.monotonic();cpu=time.process_time()
    try:
        s=Spec(path)
        if not cheap_admission(s):
            z['reason']='not literal cardinality maximum';return z
        d=P.descriptor(s.term,s.params)
        _,_,_,names,_,_,g,k=P.inspect(d)
        z.update(ground=len(g),assignments=len(g)**len(names))
        if not 1<=len(g)<=128 or z['assignments']>PROJECTION_CAP:
            z['reason']='ground or complete projection cap';return z
        t=time.monotonic()
        p=P.projection(d,PROJECTION_CAP);P.check_projection(p)
        z['projection_seconds']=time.monotonic()-t
        if not p['complete']:
            z['reason']='incomplete projection';return z
        es=B.normalized(len(g),[e['mask'] for e in p['conflicts']])
        b=D.Budget(table_entries=131072,search_nodes=WORK_CAP//64,
                   local_limit=1000,candidate_cap=4,quantum=256,max_local=128)
        v166,v163=_policies()
        c=I.Controller(_runtime(),v166,v163,b,C.Cost(WORK_CAP))
        t=time.monotonic();cert=D.drain(c.optimize(g,es,b.search_nodes))
        z['controller_seconds']=time.monotonic()-t
        t=time.monotonic();v=I.verify_any(len(g),es,cert)
        roots=[cert['conditional'],cert['fallback']] if cert.get('kind')=='conditional_intersection_v1' else [cert]
        for root in roots:
            w=frozenset(g[j] for j in range(len(g)) if root['witness']['mask']>>j&1)
            if not s.holds(w,s.params):raise ValueError('literal witness invalid')
        if not 0<=c.paid()<=WORK_CAP or c.reserve:raise ValueError('controller accounting')
        z.update(status='checked',projection=p,certificate=cert,verified=v,paid=c.paid(),
                 verify_seconds=time.monotonic()-t,literal_witness_checked=True,
                 stats=c.stats(),incremental=getattr(c,'incremental_trace',None),
                 component=getattr(c,'component_trace',None),obligations=getattr(c,'obligation_trace',[]))
        return z
    except P.Unsupported as e:
        z['reason']=str(e);return z
    except Exception as e:
        z.update(status='failed',reason=repr(e));return z
    finally:
        z.update(elapsed=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)

def _worker(path,out):
    _write(out,native_attempt(path))

def bounded_native(path,seconds):
    start=time.monotonic()
    if seconds<MIN_NATIVE_SECONDS:return dict(status='not_attempted',reason='insufficient budget',elapsed=0.0)
    with tempfile.TemporaryDirectory(prefix='v175-native-') as d:
        out=Path(d)/'result.json'
        # Same POSIX process isolation as the general engine's existing
        # full-size stage, but native proof returns only after checker finishes.
        p=mp.get_context('fork').Process(target=_worker,args=(path,out))
        try:
            p.start();p.join(max(0,seconds-(time.monotonic()-start)))
            if p.is_alive():
                p.kill();p.join()
                return dict(status='timeout',reason='native wall share exhausted',elapsed=time.monotonic()-start)
            if p.exitcode!=0 or not out.exists():
                return dict(status='failed',reason=f'worker exit {p.exitcode}',elapsed=time.monotonic()-start)
            z=json.loads(out.read_text())
            z['worker_elapsed']=time.monotonic()-start
            return z
        except Exception as e:
            if p.pid is not None and p.is_alive():p.kill();p.join()
            return dict(status='failed',reason=repr(e),elapsed=time.monotonic()-start)
        finally:
            if p.pid is not None and not p.is_alive():p.close()

def legacy_evidence(rec):
    a=rec.get('answer');strength=rec.get('strength');how=str(rec.get('how',''))
    claim=dict(value=a,strength=strength,how=how)
    if a is None:return 'no_result',claim
    if strength in ('exhaustive','exact-structure'):
        # Old 'exact-structure' is not necessarily a proof: e.g. a claimed
        # period/symmetry checked on samples. Do not present such as exact.
        if any(x in how.lower() for x in ('sample','assum','conjecture','heuristic','approximate')):
            return 'tentative_pattern',claim
        return 'legacy_exact_claim',claim
    if strength in ('search','partial'):return 'unverified_candidate',claim
    return 'tentative_pattern',claim

def arbitrate(legacy,native):
    """Checked evidence dominates. Legacy guesses cannot tighten a bound."""
    r=dict(legacy)
    status,claim=legacy_evidence(legacy)
    r.update(legacy_claim=claim,native_route=native,answer=None,candidate=None,
             evidence_status=status,interval=None)
    if native.get('status')=='checked':
        v=native['verified'];l,u=v['lower'],v['upper']
        r['interval']=[l,u];r['candidate']=l
        r['strength']='certified-exact' if v['exact'] else 'certified-interval'
        r['evidence_status']='certified_exact' if v['exact'] else 'certified_interval'
        r['how']='complete replay-checked literal projection and checked V173 bound certificate'
        if v['exact']:r['answer']=l
        a=claim['value']
        if status=='legacy_exact_claim' and type(a) in (int,float) and not l<=a<=u:
            r['evidence_conflict']='legacy exact claim outside certified interval'
        return r
    r['strength']=claim['strength']
    if status=='legacy_exact_claim':r['answer']=claim['value']
    elif status!='no_result':r['candidate']=claim['value']
    return r

def solve(path,budget,library_path,seed,legacy_solve):
    started=time.monotonic()
    s=Spec(path)
    # No work on other objective shapes. Admission errors fail open: older
    # solver still gets the remaining budget, never a fabricated result.
    try:eligible=cheap_admission(s)
    except Exception:eligible=False
    native=bounded_native(path,max(0,budget*NATIVE_SHARE-(time.monotonic()-started))) if eligible else dict(status='not_admitted',reason='not literal cardinality maximum',elapsed=0.0)
    exact=native.get('status')=='checked' and native['verified']['exact']
    remaining=max(0,budget-(time.monotonic()-started))
    if exact or remaining<MIN_FALLBACK_SECONDS:
        legacy=dict(problem=s.name,kind=s.kind,params=s.params,budget=budget,stages={},answer=None,strength=None)
        text='Legacy route skipped: '+('checked exact result' if exact else 'budget exhausted')
        if library_path and not os.path.exists(library_path):Path(library_path).write_text('[]')
    else:
        try:legacy,text=legacy_solve(path,remaining,library_path,seed)
        except Exception as e:
            legacy=dict(problem=s.name,kind=s.kind,params=s.params,budget=budget,stages={},answer=None,strength=None,legacy_error=repr(e))
            text='Legacy route failed: '+repr(e)
    r=arbitrate(legacy,native)
    r.update(budget=budget,legacy_allocated_seconds=0.0 if exact or remaining<MIN_FALLBACK_SECONDS else remaining,
             elapsed_seconds=time.monotonic()-started,seconds=round(time.monotonic()-started,3))
    text='V175 evidence-aware result\nNative route: '+native['status']+(' ('+native['reason']+')' if 'reason' in native else '')+'\n'+text.replace('ANSWER:', 'LEGACY CLAIM:')
    text+='\nFINAL STATUS: '+r['evidence_status']
    if r['answer'] is not None:text+='\nANSWER: '+str(r['answer'])
    elif r['interval'] is not None:text+='\nCHECKED INTERVAL: '+str(r['interval'])
    elif r['candidate'] is not None:text+='\nTENTATIVE CANDIDATE (not exact): '+str(r['candidate'])
    else:text+='\nNO EXACT ANSWER'
    return r,text
