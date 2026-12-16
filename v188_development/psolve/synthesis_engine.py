"""V188 joint representation/proof program synthesis.
V187 remains an explicit retained semantic reducer; new checked programs
are tried under a bounded allocation, and only validated exact results win.
"""
import argparse,time,math,collections
from . import mission as M,mission_engine as E,reasoning as R,lazy_engine as P,lazy_symbolic as S,real_symbolic as Z,literal_eval as L
from . import cover_transform as C,fiber_transform as F,residual_unified as U,program_kernel as K,transform_core as T,state_transform as D
ERRORS=P.ERRORS+(MemoryError,)
def verify(d,cert,cap,deadline,meter=None):
    if cert.get('task_digest')!=M.digest(d) or cert.get('kind')!='v188_checked_transform':raise K.Invalid('certificate binding')
    m=meter if meter is not None else U.Meter(cap,deadline);route=cert['transformation']
    if route=='quadratic_identity':
        from . import quadratic_transform as Q
        v=Q.RealProgram(d,m).verify(cert['proof'])
        if R.encode(v)!=cert['value']:raise K.Invalid('incorrect algebraic value')
        return v,m.paid
    e,c,s,kind=S.lower(d,m)
    if route=='preferred_cover':
        p=C.construct(e,c,s,kind);v=C.check(p,cert['proof'],m)
    elif route=='integer_fibre':
        slot=cert['proof']['slot']
        if type(slot)is not int or not 0<=slot<len(e.slots):raise K.Invalid('slot')
        plan=F.Builder(e,slot).plan(T.factors(e,c),s,kind);v,_=F.execute(e,plan,kind)
    elif route=='residual_statistic':
        p=D.Compile(e).build(c,s,kind);v,_=D.Machine(p,m,cert['proof']['order']).run()
    else:raise K.Invalid('foreign proof instruction')
    if R.encode(v)!=cert['value']:raise K.Invalid('incorrect value')
    return v,m.paid

def propose(d,cap,deadline,library=None,overall_cap=None):
    m=U.Meter(cap,deadline);patterns=[];uses=[];attempts=[];stage='lower'
    try:
        e,c,s,kind=S.lower(d,m);stage='synthesis'
        # Applicability is inferred solely from lowered domains, objective
        # scopes and exact local obligations. No named problem family.
        if kind in ('minimum','maximum') and all(len(x)==2 for x in e.slots):
            try:
                p=C.construct(e,c,s,kind);search=C.Search(p,m,library)
                # Reserve at least half the total for reconstruction/check.
                if overall_cap is not None:m.cap=max(m.cap,overall_cap//2)
                try:proof=search.proof()
                finally:
                    patterns=[[list(k),n] for k,n in search.patterns.most_common()];uses=[[list(k),n] for k,n in search.used.items()]
                v=p['sign']*(p['offset']+C.weight(proof['witness'],p['gain']));route='preferred_cover'
                stats=dict(search.stats,variables=p['n'],constraints=len(p['edges']),source=2**p['n'])
                return result(d,m,v,route,proof,stats,patterns,uses)
            except U.Unsupported as ex:attempts.append(str(ex))
        for plan in F.try_plans(e,c,s,kind):
            try:
                v,stats=F.execute(e,plan,kind);route='integer_fibre';proof={'slot':plan['slot']}
                stats.update(source=math.prod(len(x) for x in e.slots),degree=len(plan['score'])-1,obligations=len(plan['guards']),eliminated=len(e.slots[plan['slot']]))
                return result(d,m,v,route,proof,stats,patterns,uses)
            except U.Unsupported as ex:attempts.append(str(ex))
        sizes=[len(x) for x in e.slots]
        if len(sizes)>1 and sum(sizes)*2<math.prod(sizes) and sum(sizes)<m.cap-m.paid:
            try:
                p=D.Compile(e).build(c,s,kind);order=D.order(p,m)
                v,stats=D.Machine(p,m,order).run()
                return result(d,m,v,'residual_statistic',{'order':order},stats,patterns,uses)
            except U.Unsupported as ex:attempts.append(str(ex))
        raise U.Unsupported('no economical verified transformation')
    except ERRORS as ex:
        return dict(status='unresolved',stage=stage,reason=str(ex),attempts=attempts,paid=m.paid,counts=dict(m.count),patterns=patterns,template_calls=uses)
def result(d,m,v,route,proof,stats,patterns,uses):
    if type(v) not in (int,bool,__import__('fractions').Fraction) and not (route=='quadratic_identity' and type(v)is str):raise U.Unsupported('nonexact value')
    cert=dict(kind='v188_checked_transform',task_digest=M.digest(d),transformation=route,proof=proof,value=R.encode(v))
    return dict(status='certified_exact',verified=False,certificate=cert,answer=E.norm(v),paid=m.paid,counts=dict(m.count),stats=stats,patterns=patterns,template_calls=uses)

def solve(d,cap=300000,seconds=6,catalogue=None,library=None,mode='synth'):
    start=time.monotonic();deadline=start+seconds;d=M.normalize(d)
    if mode=='baseline' or d['kind']!='evaluate':
        return P.solve(d,cap,seconds,catalogue=catalogue)
    # Cheap structural applicability screen: avoid lowering twice when no
    # finite arithmetic or binary carriers can possibly be constructed.
    # Real semantics and literal scalar paths are retained explicitly.
    t=R.decode(d['term'])
    if t.op not in ('count','exists','forall','minimum','maximum','total'):
        return P.solve(d,cap,seconds,catalogue=catalogue)
    real=any(x.op=='dom_reals' for x in __import__('psolve.terms',fromlist=['walk']).walk(t.args[1]))
    if real and t.op not in ('minimum','maximum'):
        return P.solve(d,cap,seconds,catalogue=catalogue)
    # Both solver and checker must fit the global cap. Reuse up to half
    # for construction/check; fallback only receives remaining resources.
    # For large binary optimization, more of the budget is allocated to
    # the new proof search as long as verification reserve remains.
    if real:
        m=U.Meter(cap//3,deadline)
        try:
            from . import quadratic_transform as Q
            v,proof=Q.RealProgram(d,m).search();attempt=result(d,m,v,'quadratic_identity',proof,{},[],[])
        except ERRORS as ex:attempt=dict(status='unresolved',reason=str(ex),paid=m.paid,stage='quadratic_synthesis')
    else:attempt=propose(d,cap//3,deadline,library,overall_cap=cap)
    used=attempt['paid']
    if attempt['status']=='certified_exact':
        try:
            vm=U.Meter(cap-used,deadline);v,paid=verify(d,attempt['certificate'],cap-used,deadline,meter=vm)
            return dict(attempt,verified=True,answer=E.norm(v),chosen='synthesized',replay_paid=paid,total_paid=used+paid,task_digest=M.digest(d),elapsed=time.monotonic()-start)
        except ERRORS as ex:
            used+=vm.paid;attempt.update(status='unresolved',answer=None,replay_error=str(ex),failed_check_paid=vm.paid)
    if used<cap and time.monotonic()<deadline:
        r=P.solve(d,cap-used,max(0,deadline-time.monotonic()),catalogue=catalogue)
        r.update(total_paid=used+r.get('total_paid',0),synthesis_attempt=attempt,elapsed=time.monotonic()-start)
        return r
    return dict(attempt,verified=False,answer=None,chosen='synthesized',task_digest=M.digest(d),total_paid=used,elapsed=time.monotonic()-start)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--cap',type=int,default=300000);ap.add_argument('--seconds',type=float,default=6);ap.add_argument('--catalogue');ap.add_argument('--library');ap.add_argument('--mode',default='synth',choices=['synth','baseline']);ap.add_argument('--out',required=True);a=ap.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    r=solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.library) if a.library else None,a.mode);E.dump(a.out,r)
if __name__=='__main__':main()
