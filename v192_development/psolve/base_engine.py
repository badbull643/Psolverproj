"""V192 B interpreter, recursively checked task/proof graph and named objects.
Native task alternatives are data objects; all child requests use subtask().
Legacy solvers remain a checked capability, not a new primitive theorem.
"""
import argparse,collections,time
from fractions import Fraction as F
from . import base_objects as B,base_ring as P,mission as M,reasoning as R,mission_engine as E,residual_unified as U,program_kernel as K
Invalid=K.Invalid
REJECT=(Invalid,U.Unsupported,ValueError,TypeError,KeyError,IndexError,ArithmeticError,RecursionError)
def req(a,o,*xs):return a.call('task/'+o,*xs)
def proof(a,t,o,*xs):return a.call('proof',t,a.call('proof/'+o,*xs))
def declare(a,vs):return a.datum(tuple(sorted(vs)))
def freeze_params(a,t,ps):
    if t.op=='term/param':
        if len(t.args)!=1 or t.args[0].atom not in ps:raise Invalid('parameter binding')
        return P.const(a,ps[t.args[0].atom]) if type(ps[t.args[0].atom]) in (int,F) else a.call('term/const',a.datum(ps[t.args[0].atom]))
    if t.op=='term/const' or t.op=='term/var':return t
    if t.kind!='apply' or not t.op.startswith('term/'):raise Invalid('term representation')
    return a.call(t.op,*(freeze_params(a,x,ps) for x in t.args))
def mission_task(a,d):
    d=M.normalize(d)
    if d['kind']=='construct':return req(a,'construct',a.datum(d))
    return req(a,'evaluate',a.term(R.decode(d['term'])),a.datum(d['parameters']))
def mission(a,t):
    if t.op=='task/construct':return M.normalize(a.value(B.need(t,t.op,1)[0]))
    x,p=B.need(t,'task/evaluate',2)
    return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=a.value(p),term=R.encode(a.to_term(x))))
def total_parts(a,t,scope,m):
    x,dom,body,guard=B.need(t,'term/total',4)
    s=B.need(x,'term/var',1)[0]
    if s.kind!='atom' or type(s.atom) is not str or s.atom in scope:raise Invalid('binder scope')
    l,h=B.need(dom,'term/dom_integers',2)
    if B.need(guard,'term/const',1)[0].atom is not True:raise Invalid('nontrivial sum guard')
    l,h=(P.numeric(P.polynomial(z,scope,m)) for z in (l,h))
    if type(l) is not int or type(h) is not int:raise Invalid('noninteger or open bounds')
    return s.atom,l,h,body
def family(a,p,x,m):
    coefficients=P.coefficients(p,x)
    # Canonical variables are local to the defining relation. The
    # coefficient holes abstract *all* numeric bindings and outer variables.
    v='_index';cs={};terms={}
    for k,c in sorted(coefficients.items()):
        name='_coef'+str(k);cs[name]=P.render(a,c)
        terms[tuple(sorted((name,)+(v,)*k))]=F(1)
    f=P.render(a,terms);s=declare(a,(*cs,v))
    return req(a,'potential',f,a.atom(v),s),cs
def potential_parts(a,t):
    f,x,s=B.need(t,'task/potential',3);vs=P.scope(a,s)
    if x.kind!='atom' or type(x.atom) is not str or x.atom not in vs:raise Invalid('potential variable')
    return f,x.atom,s,vs
def name_task(a,f,g,x,s):return req(a,'name',a.call('claim',req(a,'equal',P.diff(a,g,x),f,s),a.atom(True)))
def value_of_name(a,q):
    f,g,x,s=B.need(q,'definition/potential',4);return g
def bound_result(a,g,coeffs,x,lo,hi,scope,m):
    u=P.substitute(a,g,{**coeffs,x:P.const(a,hi+1)})
    v=P.substitute(a,g,{**coeffs,x:P.const(a,lo)})
    return P.render(a,P.polynomial(P.expr(a,'sub',u,v),scope,m))
def legacy_verify(d,route,cert,m):
    from . import discovery_engine as D,agenda_engine as A,composition_engine as N,synthesis_engine as S,lazy_engine as L,literal_eval as I,real_symbolic as Z,construct_unified as C
    if d['kind']=='construct':
        C.verify(d,cert);m.pay('inherited_construction_verify',cert.get('rows',1));return None
    f={'discover':D.verify,'agenda':A.verify,'composed':N.verify,'synthesized':S.verify,'lazy':L.verify,'literal':I.verify,'real-cells':Z.verify,'real-box':Z.verify_box}[route]
    v,paid,*_=f(d,cert,m.cap-m.paid,m.deadline);m.pay('inherited_verify',paid);return E.norm(v)

class Checker:
    def __init__(self,a,m,already=None):
        self.a=a;self.m=m;self.cache={};self.already=already if already is not None else {}
    def check(self,t,w):
        a=self.a;m=self.m;m.pay('B_verify')
        if w in self.cache:
            t0,v=self.cache[w]
            if t is not t0:raise Invalid('foreign memo proof')
            return v
        t0,b=B.need(w,'proof',2)
        if t is not t0:raise Invalid('foreign proof task')
        r=b.op;z=b.args
        if r=='proof/inherited':
            route,cert,answer=B.need(b,r,3);d=mission(a,t)
            if w in self.already:v=self.already[w]
            else:v=legacy_verify(d,a.value(route),a.value(cert),m)
            if type(v) is not type(a.value(answer)) or v!=a.value(answer):raise Invalid('legacy answer')
            out=answer
        elif r=='proof/equal-ring':
            if z:raise Invalid('ring proof payload')
            l,h,s=B.need(t,'task/equal',3);vs=P.scope(a,s)
            if P.polynomial(l,vs,m)!=P.polynomial(h,vs,m):raise Invalid('polynomial equality false')
            out=a.atom(True)
        elif r=='proof/name':
            claim,=B.need(t,'task/name',1);p,=B.need(b,r,1)
            obligation,expected=B.need(claim,'claim',2)
            if self.check(obligation,p) is not expected:raise Invalid('name claim does not hold')
            out=a.call('definition/checked',claim)
        elif r=='proof/subtask':
            child,=B.need(t,'task/subtask',1);p,=B.need(b,r,1)
            out=self.check(child,p)
        elif r=='proof/potential':
            f,x,s,vs=potential_parts(a,t);g,p,deps=B.need(b,r,3)
            if deps.kind!='tuple':raise Invalid('potential dependencies')
            if deps.args:
                cs=P.coefficients(P.polynomial(f,vs,m),x);combined={}
                if len(cs)!=len(deps.args):raise Invalid('wrong constituent count')
                for (d,c),subproof in zip(sorted(cs.items()),deps.args):
                    mono=P.render(a,{(x,)*d:F(1)})
                    subt=req(a,'potential',mono,a.atom(x),declare(a,{x}))
                    subg=value_of_name(a,self.check(subt,subproof))
                    combined=P.add(combined,P.mul(c,P.polynomial(subg,{x},m),m),m)
                if combined!=P.polynomial(g,vs,m):raise Invalid('foreign combination')
            self.check(name_task(a,f,g,x,s),p)
            out=a.call('definition/potential',f,g,a.atom(x),s)
        elif r=='proof/ring-normal':
            x,s=B.need(t,'task/reduce',2);y,=B.need(b,r,1);vs=P.scope(a,s)
            if P.polynomial(x,vs,m)!=P.polynomial(y,vs,m):raise Invalid('ring normalization')
            out=y
        elif r=='proof/compose':
            x,s=B.need(t,'task/reduce',2);y,ps=B.need(b,r,2);vs=P.scope(a,s)
            if x.op not in ('term/add','term/sub','term/mul','term/div','term/pow','term/neg') or ps.kind!='tuple' or len(ps.args)!=len(x.args):raise Invalid('composition shape')
            xs=[self.check(req(a,'reduce',v,s),p) for v,p in zip(x.args,ps.args)]
            if P.polynomial(a.call(x.op,*xs),vs,m)!=P.polynomial(y,vs,m):raise Invalid('composition result')
            out=y
        elif r=='proof/empty-total':
            x,s=B.need(t,'task/reduce',2);vs=P.scope(a,s);_,lo,hi,_=total_parts(a,x,vs,m)
            if z or hi>=lo:raise Invalid('not empty')
            out=P.const(a,0)
        elif r=='proof/telescope':
            x,s=B.need(t,'task/reduce',2);vs=P.scope(a,s);v,lo,hi,body=total_parts(a,x,vs,m)
            if hi<lo:raise Invalid('empty telescope')
            y,p,q=B.need(b,r,3)
            b0=self.check(req(a,'reduce',body,declare(a,vs|{v})),p)
            family_task,cs=family(a,P.polynomial(b0,vs|{v},m),v,m)
            g=value_of_name(a,self.check(family_task,q))
            expected=bound_result(a,g,cs,'_index',lo,hi,vs,m)
            if P.polynomial(y,vs,m)!=P.polynomial(expected,vs,m):raise Invalid('telescoping answer')
            out=y
        elif r=='proof/evaluate':
            x,env=B.need(t,'task/evaluate',2);p,=B.need(b,r,1)
            y=self.check(req(a,'reduce',freeze_params(a,x,a.value(env)),declare(a,())),p)
            out=a.atom(P.numeric(P.polynomial(y,frozenset(),m)))
        else:raise Invalid('unknown B proof rule')
        self.cache[w]=(t,out);return out

# All executable proposal capabilities are inspectable B objects. Their
# native implementations are declared, and the verifier never calls them.
OPERATIONS=(
 ('eval-reduce','evaluate','eval_reduce'),('inherited','evaluate','inherited'),
 ('inherited','construct','inherited'),('ring-normalize','reduce','ring_normal'),
 ('compose','reduce','compose'),('telescope','reduce','telescope'),
 ('ring-equality','equal','equal'),('name','name','name'),('subtask','subtask','delegate'),
 ('combine-subpotentials','potential','combine'),('synthesize-difference','potential','synth'),
)

class Engine:
    def __init__(self,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),native=True):
        self.m=U.Meter(cap,time.monotonic()+seconds);self.a=B.Arena(self.m)
        self.catalogue=catalogue;self.legacy_library=legacy_library;self.native=native;self.already={};self.checker=Checker(self.a,self.m,self.already)
        self.stats=collections.Counter();self.trace=[];self.memo={};self.active=set();self.names={};self.initial={};self.history=[]
        self.ops=[self.a.call('capability',self.a.symbol(n),self.a.symbol('task/'+k),self.a.symbol(fn)) for n,k,fn in OPERATIONS]
        self.library_rows=library;self.loaded=False
    def load_library(self):
        if self.loaded:return
        self.loaded=True
        for row in self.library_rows:
            q=self.a.unpack(row);t,_=B.need(q,'proof',2)
            if t.op!='task/potential':raise Invalid('library must contain general potential definitions')
            # Every imported object is replayed before first use, not trusted
            # on load. No cached numeric problem result is admitted.
            self.initial[t]=q
    def event(self,k,t,**extra):
        self.stats[k]+=1
        if len(self.trace)<160:self.trace.append(dict(event=k,task=t.op,paid=self.m.paid,**extra))
    def subtask(self,t):
        self.event('subtask',t)
        return self.solve(t)
    def solve(self,t):
        self.m.pay('B_task')
        if t in self.memo:
            self.event('shared_task',t);return self.memo[t]
        if t in self.active:raise Invalid('cyclic task')
        self.active.add(t);self.event('opened',t)
        try:
            if t.op=='task/potential':self.load_library()
            if t in self.initial:
                try:
                    w=self.initial[t];out=self.checker.check(t,w)
                    self.event('learned_invocation',t);self.memo[t]=(out,w);return out,w
                except REJECT:self.event('rejected_learned',t)
            errors=[]
            for op in self.ops:
                n,k,fn=op.args
                if k.atom!=t.op or not self.native and fn.atom!='inherited':continue
                self.m.pay('B_proposal');self.event('proposed',t,operation=n.atom)
                try:
                    w=getattr(self,fn.atom)(t);out=self.checker.check(t,w)
                    self.memo[t]=(out,w);self.event('checked',t,operation=n.atom)
                    if t.op=='task/potential':
                        self.names[t]=w;self.event('named',t)
                    return out,w
                except REJECT as ex:
                    errors.append(str(ex)[:150]);self.event('rejected',t,operation=n.atom,reason=str(ex)[:100])
            raise U.Unsupported('no checked B proof: '+('; '.join(errors[-4:])))
        finally:self.active.remove(t)
    def eval_reduce(self,t):
        a=self.a;x,p=B.need(t,'task/evaluate',2)
        # Avoid undertaking an unbounded simplification of unsupported
        # logical/finite/real terms; it remains a competing legacy capability.
        y,w=self.subtask(req(a,'reduce',freeze_params(a,x,a.value(p)),declare(a,())))
        return proof(a,t,'evaluate',w)
    def inherited(self,t):
        from . import discovery_engine as D
        a=self.a;d=mission(a,t);remaining=self.m.cap-self.m.paid
        r=D.solve(d,remaining,max(0,self.m.deadline-time.monotonic()),self.catalogue,library=self.legacy_library)
        self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid','elapsed')})
        self.m.pay('inherited_work',int(r.get('total_paid',0)))
        if not r.get('verified') or not r.get('certificate'):raise U.Unsupported(r.get('reason','inherited unresolved'))
        # D.solve independently checks the returned proof before setting verified.
        # External replay rechecks the serialized inherited certificate from B.
        w=proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')))
        self.already[w]=r.get('answer');return w
    def ring_normal(self,t):
        a=self.a;x,s=B.need(t,'task/reduce',2);p=P.polynomial(x,P.scope(a,s),self.m)
        return proof(a,t,'ring-normal',P.render(a,p))
    def compose(self,t):
        a=self.a;x,s=B.need(t,'task/reduce',2)
        if x.op not in ('term/add','term/sub','term/mul','term/div','term/pow','term/neg'):raise Invalid('not compositional ring syntax')
        rows=[self.subtask(req(a,'reduce',z,s)) for z in x.args]
        y=P.render(a,P.polynomial(a.call(x.op,*(v for v,_ in rows)),P.scope(a,s),self.m))
        return proof(a,t,'compose',y,a.seq(*(w for _,w in rows)))
    def telescope(self,t):
        a=self.a;m=self.m;x,s=B.need(t,'task/reduce',2);vs=P.scope(a,s);v,l,h,body=total_parts(a,x,vs,m)
        if h<l:return proof(a,t,'empty-total')
        y,p=self.subtask(req(a,'reduce',body,declare(a,vs|{v})))
        ft,cs=family(a,P.polynomial(y,vs|{v},m),v,m)
        q,w=self.subtask(ft);g=value_of_name(a,q)
        out=bound_result(a,g,cs,'_index',l,h,vs,m)
        return proof(a,t,'telescope',out,p,w)
    def equal(self,t):return proof(self.a,t,'equal-ring')
    def name(self,t):
        a=self.a;claim,=B.need(t,'task/name',1);obligation,expected=B.need(claim,'claim',2)
        value,p=self.subtask(obligation)
        if value is not expected:raise Invalid('name claim does not hold')
        return proof(a,t,'name',p)
    def delegate(self,t):
        a=self.a;child,=B.need(t,'task/subtask',1)
        _,p=self.subtask(child)
        return proof(a,t,'subtask',p)
    def combine(self,t):
        a=self.a;m=self.m;f,x,s,vs=potential_parts(a,t)
        p=P.polynomial(f,vs,m);cs=P.coefficients(p,x);g={};deps=[]
        # This is a generic linearity proposal: no finite list of degrees.
        # Each constituent is independently constructed/named by a subtask.
        if len(cs)==1 and next(iter(cs.values()))=={():F(1)}:raise Invalid('atomic monomial potential')
        for d,c in sorted(cs.items()):
            mono=P.render(a,{(x,)*d:F(1)})
            sub=req(a,'potential',mono,a.atom(x),declare(a,{x}))
            q,w=self.subtask(sub);deps.append(w)
            g=P.add(g,P.mul(c,P.polynomial(value_of_name(a,q),{x},m),m),m)
        y=P.render(a,g)
        _,w=self.subtask(name_task(a,f,y,x,s))
        return proof(a,t,'potential',y,w,a.seq(*deps))
    def synth(self,t):
        a=self.a;f,x,s,vs=potential_parts(a,t);y=P.potential(a,f,x,vs,self.m)
        _,w=self.subtask(name_task(a,f,y,x,s))
        return proof(a,t,'potential',y,w,a.seq())
    def export_names(self):
        return [self.a.pack(w) for w in self.names.values()]

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),native=True):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='base',task_digest=M.digest(d))
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,native);t=mission_task(en.a,d)
        v,w=en.solve(t)
        answer=E.norm(en.a.value(v))
        cert=en.a.pack(w)
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count))
    return r

def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=B.Arena(m);t=mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w)
    return a.value(v),m.paid

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--adapter-only',action='store_true');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    r=solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),not a.adapter_only)
    E.dump(a.out,r)
if __name__=='__main__':main()
