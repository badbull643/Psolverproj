"""V189 unified proof-program solver and separately callable checker.
The measured V188 engine is explicitly retained as a fallback with only
the remaining nominal work and elapsed wall budget.
"""
import argparse,time,collections
from . import mission as M,mission_engine as E,reasoning as R,terms as T,proof_ir as I,synthesis_engine as V,residual_unified as U,program_kernel as K
ERRORS=V.ERRORS
def verify(d,cert,cap,deadline,meter=None):
    d=M.normalize(d)
    if cert.get('kind')!='v189_composition' or cert.get('task_digest')!=M.digest(d):raise K.Invalid('certificate binding')
    m=U.Meter(cap,deadline) if meter is None else meter
    v,_=I.Interpreter(m).closed(R.decode(d['term']),d['parameters'],cert['program'])
    if R.encode(v)!=cert['value']:raise K.Invalid('certificate value')
    return v,m.paid
def summarize(program):
    ops=collections.Counter()
    def walk(x,depth=0):
        if isinstance(x,dict):
            d=depth
            if 'op' in x:ops[x['op']]+=1;d+=1
            return max([d]+[walk(v,d) for k,v in x.items() if k not in ('trace','proof')])
        if isinstance(x,list):return max([depth]+[walk(v,depth) for v in x])
        return depth
    depth=walk(program);return dict(operations=dict(ops),depth=depth)
def eligible(t):
    # Economic screen on literal representation, not task labels.
    # New composition is particularly useful when independent coordinate
    # domains, nested dependent binders or multi-counter continuations exist.
    if t.op not in I.KINDS:return False
    if I.dependent(t):return True
    from . import hyper_program as H
    if H.eligible(t):return True
    dom=t.args[1];real=any(x.op=='dom_reals' for x in T.walk(dom))
    if real:return t.op in ('minimum','maximum') and dom.op=='dom_tuples'
    if dom.op in ('dom_integers','dom_tuples'):return True
    if t.op in ('count','exists','forall','total'):return True
    # A preference-bound optimum on unrestricted binary coordinates is
    # already handled economically by the retained V188 proof engine.
    return False
def solve(d,cap=300000,seconds=6,catalogue=None,library=None,mode='unified'):
    d=M.normalize(d);start=time.monotonic();deadline=start+seconds
    if mode=='baseline' or d['kind']!='evaluate' or not eligible(R.decode(d['term'])):
        return V.solve(d,cap,seconds,catalogue=catalogue)
    m=U.Meter(cap//2,deadline);engine=I.Interpreter(m,library);attempt={}
    try:
        v,program=engine.closed(R.decode(d['term']),d['parameters']);cert=dict(kind='v189_composition',task_digest=M.digest(d),program=program,value=R.encode(v))
        checker=U.Meter(cap-m.paid,deadline)
        try:
            v,paid=verify(d,cert,cap-m.paid,deadline,checker)
            return dict(status='certified_exact',verified=True,chosen='composed',task_digest=M.digest(d),certificate=cert,answer=E.norm(v),paid=m.paid,replay_paid=paid,total_paid=m.paid+paid,stats=dict(engine.stats),structure=summarize(program),observations=engine.observations,elapsed=time.monotonic()-start)
        except ERRORS as ex:attempt=dict(reason=str(ex),check_paid=checker.paid,program=program)
    except ERRORS as ex:attempt=dict(reason=str(ex))
    used=m.paid+attempt.get('check_paid',0);attempt.update(paid=used,counts=dict(m.count),stats=dict(engine.stats),observations=engine.observations)
    if used<cap and time.monotonic()<deadline:
        r=V.solve(d,cap-used,max(0,deadline-time.monotonic()),catalogue=catalogue)
        r.update(total_paid=used+r.get('total_paid',0),composition_attempt=attempt,elapsed=time.monotonic()-start)
        return r
    return dict(status='unresolved',verified=False,chosen='composed',task_digest=M.digest(d),reason=attempt['reason'],composition_attempt=attempt,total_paid=used,elapsed=time.monotonic()-start)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--cap',type=int,default=300000);ap.add_argument('--seconds',type=float,default=6);ap.add_argument('--catalogue');ap.add_argument('--library');ap.add_argument('--mode',default='unified',choices=['unified','baseline']);ap.add_argument('--out',required=True);a=ap.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.library) if a.library else None,a.mode))
if __name__=='__main__':main()
