"""V187: construct symbolic carrier and continuation programs from a
portable term; replay without reference answers. Finite exact only."""
import argparse,time
from fractions import Fraction
from . import mission as M, mission_engine as E, reasoning as R,residual_unified as U
from . import lazy_symbolic as S,lazy_reduce as V,real_symbolic as Z,literal_eval as L,program_kernel as K,open_growth as O
ERRORS=(U.Unsupported,U.Stop,K.Invalid,ValueError,TypeError,ArithmeticError,KeyError,IndexError,RecursionError)
def derive(d,cap,deadline,project=True,catalogue=None):
    m=U.Meter(cap,deadline);stage='lower';e=None;vm=None;rep=[];source=None
    try:
        e,c,s,kind=S.lower(d,m)
        n=len(e.slots);source=1
        for x in e.slots:source*=len(x)
        stage='representation'
        if project:
            discovery=S.Demands(e,catalogue);c,s,w,live,rep=discovery.construct(c,s,kind)
        else:discovery=None;w=[];live=set(range(n))
        stage='continuation'
        vm=V.VM(e,kind);v,order=vm.init(c,s,w,live)
        if type(v) not in (int,bool,Fraction):raise U.Unsupported('nonexact scalar')
        proof=dict(kind='v187_lazy_program',task_digest=M.digest(d),project=project,value=R.encode(v),
                   program=rep,elimination_order=order,stats=dict(vm.stats),counts=dict(m.count),paid=m.paid,source_assignments=source,
                   carrier_assignments=__import__('math').prod(len(e.slots[k]) for k in live),source_slots=n,carrier_slots=len(live),nodes=len(e.nodes),templates=discovery.templates if discovery else {},
                   template_calls=discovery.calls if discovery else [],used_templates=discovery.used if discovery else {})
        return dict(status='certified_exact',certificate=proof,paid=m.paid,counts=dict(m.count),answer=E.norm(v))
    except ERRORS as ex:
        return dict(status='unresolved',stage=stage,reason=str(ex),paid=m.paid,counts=dict(m.count),source_assignments=source,program=rep,
                    continuation_stats=dict(vm.stats) if vm else {},obligation=dict(kind='unresolved_denotation',stage=stage,reason=str(ex)))
def verify(d,cert,cap,deadline):
    if cert['kind']!='v187_lazy_program' or cert['task_digest']!=M.digest(d) or cert['paid']>cap:raise K.Invalid('bad proof task/budget')
    r=derive(d,cert['paid'],deadline,cert['project'],cert['used_templates'])
    if r.get('certificate')!=cert:raise K.Invalid('symbolic proof replay mismatch')
    return R.decode(cert['value']),r['paid']
def solve(d,cap=300000,seconds=6,project=True,catalogue=None):
    start=time.monotonic();deadline=start+seconds;d=M.normalize(d)
    if d['kind']=='construct':
        r=E.worker(d,'construct-empty',seconds,cap,O.empty())
        return dict(r,task_digest=M.digest(d),chosen='v185-construction',elapsed=time.monotonic()-start)
    if d['kind']!='evaluate':return dict(status='outside',verified=False,task_digest=M.digest(d))
    r=derive(d,cap//2,deadline,project,catalogue);r.update(verified=False,chosen='lazy',task_digest=M.digest(d),total_paid=r['paid'])
    if r['status']=='certified_exact':
        try:
            v,p=verify(d,r['certificate'],cap-r['paid'],deadline);r.update(verified=True,answer=E.norm(v),replay_paid=p,total_paid=r['paid']+p)
        except ERRORS as ex:r.update(status='unresolved',answer=None,replay_error=str(ex))
    elif r['stage']=='lower' and r.get('reason')=='nonfinite domain' and r['paid']<cap//2:
        # The failed finite carrier establishes a scoped obligation. Build
        # the exact polynomial sign-cell representation when applicable.
        q=Z.derive(d,cap//2-r['paid'],deadline)
        if q['status']=='certified_exact':
            try:
                v,p=Z.verify(d,q['certificate'],cap-r['paid']-q['paid'],deadline)
                return dict(q,verified=True,answer=E.norm(v),chosen='real-cells',failed_representation=r,
                            total_paid=r['paid']+q['paid']+p,task_digest=M.digest(d),elapsed=time.monotonic()-start)
            except ERRORS as ex:q.update(status='unresolved',replay_error=str(ex))
        if q['status']=='unresolved' and q.get('reason')=='not univariate real' and r['paid']+q['paid']<cap//2:
            b=Z.derive_box(d,cap//2-r['paid']-q['paid'],deadline)
            if b['status']=='certified_exact':
                try:
                    v,p=Z.verify_box(d,b['certificate'],cap-r['paid']-q['paid']-b['paid'],deadline)
                    return dict(b,verified=True,answer=E.norm(v),chosen='real-box',failed_representation=r,
                                total_paid=r['paid']+q['paid']+b['paid']+p,task_digest=M.digest(d),elapsed=time.monotonic()-start)
                except ERRORS as ex:b.update(status='unresolved',replay_error=str(ex))
            r['box_attempt']=b;r['total_paid']+=b['paid']
        r['real_attempt']=q;r['total_paid']+=q['paid']
    elif r['stage'] in ('lower','representation') and r['paid']<cap//2:
        q=L.derive(d,cap//2-r['paid'],deadline)
        if q['status']=='certified_exact':
            try:
                v,p=L.verify(d,q['certificate'],cap-r['paid']-q['paid'],deadline)
                return dict(q,verified=True,answer=E.norm(v),chosen='literal',failed_representation=r,
                            total_paid=r['paid']+q['paid']+p,task_digest=M.digest(d),elapsed=time.monotonic()-start)
            except ERRORS as ex:q.update(status='unresolved',replay_error=str(ex))
        r['literal_attempt']=q;r['total_paid']+=q['paid']
    r['elapsed']=time.monotonic()-start;return r
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--cap',type=int,default=300000);ap.add_argument('--seconds',type=float,default=6);ap.add_argument('--no-project',action='store_true');ap.add_argument('--catalogue');ap.add_argument('--out',required=True);a=ap.parse_args()
    import os
    if os.name=='posix':
        import resource
        resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    r=solve(E.read(a.input),a.cap,a.seconds,not a.no_project,E.read(a.catalogue) if a.catalogue else None);E.dump(a.out,r)
if __name__=='__main__':main()
