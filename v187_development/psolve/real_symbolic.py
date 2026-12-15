"""A symbolic real-carrier constructor. For univariate rational
polynomials, construct sign-invariant cells from Sturm proofs; a finite
sample is NEVER interpreted as a universal theorem. Exact rational
optimum candidates are checked through bound AND attainment obligations.
SymPy supplies polynomial arithmetic and candidate resultants, not answers.
"""
import time,math,collections
from fractions import Fraction
from . import terms as T,reasoning as R,mission as M,residual_unified as U,program_kernel as K,mission_engine as E

class Cells:
    def __init__(self,m):
        import sympy as sp
        self.sp=sp;self.x=sp.Symbol('_x');self.m=m;self.sturms={};self.proofs=[]
    def poly(self,x):
        p=self.sp.Poly(x,self.x,domain='QQ')
        self.m.pay('polynomial_coefficient',max(1,p.degree()+1) if not p.is_zero else 1);return p
    def term(self,t,env):
        self.m.pay('real_term');o,a=t.op,t.args
        if o=='var' or o=='param':return env[a[0]]
        if o=='const':
            if type(a[0]) in (int,bool):return a[0]
            raise U.Unsupported('non-polynomial constant')
        if o in ('and','or','not'):
            return (o,*(self.term(v,env) for v in a))
        if o in ('eq','ne','lt','le'):
            v,w=(self.term(q,env) for q in a);return ('atom',o,self.poly(v-w))
        if o in ('add','sub','mul','neg','div','pow'):
            vs=[self.term(q,env) for q in a];x=vs[0]
            if o=='neg':return -x
            y=vs[1]
            if o=='add':return x+y
            if o=='sub':return x-y
            if o=='mul':return self.poly(x*y).as_expr()
            if o=='div' and self.poly(y).degree()<=0 and y!=0:return self.poly(x/self.sp.Rational(y)).as_expr()
            if o=='pow' and type(y) is int and y>=0:
                self.m.pay('polynomial_power',max(1,y));return self.poly(x**y).as_expr()
        raise U.Unsupported('outside rational polynomial language: '+o)
    def atoms(self,q):
        if type(q) is bool:return []
        if type(q) is int:return []
        if not isinstance(q,tuple):raise U.Unsupported('not a real predicate')
        if q[0]=='atom':return [q[2]]
        return [p for x in q[1:] for p in self.atoms(x)]
    def test(self,q,sign):
        if type(q) in (bool,int):return bool(q)
        o,*a=q
        if o=='and':return all(self.test(v,sign) for v in a)
        if o=='or':return any(self.test(v,sign) for v in a)
        if o=='not':return not self.test(a[0],sign)
        if o=='atom':
            op,p=a;s=sign(p)
            return {'eq':s==0,'ne':s!=0,'lt':s<0,'le':s<=0}[op]
        raise U.Unsupported('bad sign predicate')
    def sg(self,v):return 0 if v==0 else 1 if v>0 else -1
    def sturm(self,p):
        p=p.sqf_part()
        if p in self.sturms:return self.sturms[p]
        self.m.pay('sturm_polynomial',max(1,p.degree()+1))
        if p.degree()<=0:return []
        s=[p,p.diff()]
        while not s[-1].is_zero:
            self.m.pay('sturm_remainder',max(1,s[-2].degree()+1)*max(1,s[-1].degree()+1))
            r=-s[-2].rem(s[-1])
            if r.is_zero:break
            s.append(r)
        self.sturms[p]=s;return s
    def var(self,p,t,side):
        signs=[]
        for q in self.sturm(p):
            k=0;z=q.eval(t);self.m.pay('sturm_sign')
            while z==0:
                q=q.diff();k+=1;z=q.eval(t);self.m.pay('sturm_sign')
                if q.is_zero:raise U.Unsupported('zero in sturm sequence')
            signs.append(self.sg(z)*(side**k))
        return sum(a!=b for a,b in zip(signs,signs[1:]))
    def count(self,p,a,b):
        if a>=b or p.is_zero or p.degree()<=0:return 0
        return self.var(p,a,1)-self.var(p,b,-1)
    def projection(self,polys):
        p=self.poly(1)
        for f in dict.fromkeys(polys):
            if not f.is_zero and f.degree()>0:
                # Squarefree lcm, not a guessed grid.
                self.m.pay('projection_product',(p.degree()+1)*(f.degree()+1));p=p.lcm(f.sqf_part())
        return p
    def isolate(self,p,a,b):
        if p.degree()<=0:return []
        out=[]
        if p.eval(a)==0:out.append((a,a))
        if b!=a and p.eval(b)==0:out.append((b,b))
        def rec(l,h,n):
            self.m.pay('root_region')
            if not n:return
            if n==1 and p.eval(l)!=0 and p.eval(h)!=0:out.append((l,h));return
            mid=(l+h)/2
            k=self.count(p,l,mid);j=self.count(p,mid,h);z=int(p.eval(mid)==0)
            if k+j+z!=n:raise K.Invalid('Sturm partition mismatch')
            if z:out.append((mid,mid))
            rec(l,mid,k);rec(mid,h,j)
        rec(a,b,self.count(p,a,b));out.sort();return out
    def cells(self,q,lo,hi):
        p=self.projection(self.atoms(q))
        roots=self.isolate(p,lo,hi);point=[];open_truth=[]
        # Algebraic root sign is proved by the root count of each atom
        # inside a projection isolator; its roots are contained in p.
        for a,b in roots:
            self.m.pay('sign_cell')
            def sign(f):
                if f.is_zero:return 0
                if a==b:return self.sg(f.eval(a))
                if self.count(f,a,b):return 0
                return self.sg(f.eval((a+b)/2))
            point.append(self.test(q,sign))
        edges=[(lo,roots[0][0])] if roots else [(lo,hi)]
        edges += [(r[1],s[0]) for r,s in zip(roots,roots[1:])]
        if roots:edges.append((roots[-1][1],hi))
        # An isolating interval may touch the domain endpoint or another
        # isolator; its non-root endpoint is a legitimate sample of the
        # intervening open sign cell. Exact endpoint roots are excluded.
        if lo<hi:
            for i,(a,b) in enumerate(edges):
                if a>b:raise K.Invalid('overlap')
                if a==b and p.eval(a)==0:continue
                self.m.pay('sign_cell');x=(a+b)/2
                open_truth.append(self.test(q,lambda f:self.sg(f.eval(x))))
        else:
            if not roots:point.append(self.test(q,lambda f:self.sg(f.eval(lo))))
        self.proofs.append(dict(degree=p.degree(),isolators=[[str(a),str(b)] for a,b in roots],root_truth=point,open_truth=open_truth))
        return point,open_truth
    def exists(self,q,l,h):
        a,b=self.cells(q,l,h);return any(a) or any(b)
    def optimum(self,q,f,l,h,kind):
        sp=self.sp;y=sp.Symbol('_value');p=self.projection(self.atoms(q));values={f.eval(l),f.eval(h)}
        for hpoly in (f.diff(),p):
            if hpoly.is_zero or hpoly.degree()<=0:continue
            self.m.pay('resultant_candidate',(f.degree()+1)*(hpoly.degree()+1))
            res=sp.Poly(sp.resultant(f.as_expr()-y,hpoly.as_expr(),self.x),y,domain='QQ')
            if not res.is_zero:values.update(res.ground_roots())
        for v in sorted(values,reverse=kind=='maximum'):
            self.m.pay('optimum_candidate')
            a=('atom','eq',self.poly(f.as_expr()-v))
            b=('atom','lt',self.poly(v-f.as_expr() if kind=='maximum' else f.as_expr()-v))
            if self.exists(('and',q,a),l,h) and not self.exists(('and',q,b),l,h):
                return Fraction(int(v.p),int(v.q)) if v.q!=1 else int(v)
        raise U.Unsupported('no verified rational attained optimum')
def derive(d,cap,deadline):
    m=U.Meter(cap,deadline)
    try:
        a=R.decode(d['term']);o=a.op
        if o not in ('count','exists','forall','minimum','maximum'):raise U.Unsupported('real query operator')
        v,dom,*body=a.args
        if dom.op!='dom_reals':raise U.Unsupported('not univariate real')
        k=Cells(m);env=dict(d['parameters']);lo,hi=[k.term(x,env) for x in dom.args]
        lo,hi=k.sp.Rational(lo),k.sp.Rational(hi)
        if lo>hi:raise U.Unsupported('empty real interval')
        env[v.args[0]]=k.x;q=k.term(body[-1],env)
        if o in ('minimum','maximum'):value=k.optimum(q,k.poly(k.term(body[0],env)),lo,hi,o)
        else:
            p,s=k.cells(q,lo,hi)
            if o=='count':
                if any(s):raise U.Unsupported('positive-dimensional satisfying real set')
                value=sum(p)
            elif o=='exists':value=any(p) or any(s)
            else:value=all(p) and all(s)
        c=dict(kind='v187_real_sign_program',task_digest=M.digest(d),value=R.encode(value),paid=m.paid,counts=dict(m.count),cells=k.proofs)
        return dict(status='certified_exact',certificate=c,paid=m.paid,answer=E.norm(value))
    except (U.Unsupported,U.Stop,K.Invalid,ValueError,TypeError,ArithmeticError,KeyError,IndexError,RecursionError) as ex:
        return dict(status='unresolved',reason=str(ex),paid=m.paid,counts=dict(m.count))
def verify(d,c,cap,deadline):
    if c['kind']!='v187_real_sign_program' or c['task_digest']!=M.digest(d) or c['paid']>cap:raise K.Invalid('foreign real proof')
    r=derive(d,c['paid'],deadline)
    if r.get('certificate')!=c:raise K.Invalid('real cell replay mismatch')
    return R.decode(c['value']),r['paid']

class Interval:
    def __init__(self,l,h):self.l=l;self.h=h
    def pair(self):return self.l,self.h
class RealBox:
    """Exact cover of closed rational boxes for existence/universality.
    A witness is one rational point; a universal proof requires closure
    of every region through sound interval inclusion."""
    def __init__(self,m):self.m=m;self.nodes=0;self.closures=0;self.witness=None
    def eval(self,t,env):
        from .lazy_symbolic import Bounds
        self.m.pay('box_expression');o,a=t.op,t.args
        if o in ('param','var'):return env[a[0]]
        if o=='const':
            v=a[0];return Interval(v,v) if type(v) in (int,bool,Fraction) else v
        if o=='index':
            v,j=(self.eval(x,env) for x in a)
            if not isinstance(j,Interval) or j.l!=j.h or type(j.l) is not int:raise U.Unsupported('nonliteral coordinate')
            return v[j.l]
        if o in ('mod','floordiv'):raise U.Unsupported('non-polynomial real box operation')
        vs=[self.eval(x,env) for x in a]
        if any(not isinstance(x,Interval) for x in vs):raise U.Unsupported('non-scalar real box expression')
        b=Bounds.apply(o,[x.pair() for x in vs])
        if b is None:return self.unknown(o)
        return Interval(*b)
    def unknown(self,o):
        if o in ('eq','ne','lt','le','and','or','not','bool'):return Interval(False,True)
        raise U.Unsupported('unbounded interval '+o)
    def solve(self,t,p):
        o=t.op
        if o not in ('exists','forall'):raise U.Unsupported('real box decision only')
        v,dom,body=t.args
        if dom.op!='dom_tuples' or not all(x.op=='dom_reals' for x in dom.args):raise U.Unsupported('real box carrier')
        params={k:Interval(x,x) if type(x) in (int,bool) else x for k,x in p.items()}
        box=[]
        for d in dom.args:
            a,b=(self.eval(t,params) for t in d.args)
            if a.l!=a.h or b.l!=b.h or a.l>b.l:raise U.Unsupported('nonfinite real box')
            box.append((Fraction(a.l),Fraction(b.l)))
        target=o=='exists'
        def result(box):
            env=dict(params,**{v.args[0]:tuple(Interval(*x) for x in box)})
            x=self.eval(body,env)
            if not isinstance(x,Interval):raise U.Unsupported('not real predicate')
            return not x.l<=0<=x.h,x.pair()!=(0,0)
        agenda=collections.deque([tuple(box)])
        while agenda:
            box=agenda.popleft();self.m.pay('box_region');self.nodes+=1
            l,h=result(box)
            if l==h:
                self.closures+=1
                if l==target:return target
                continue
            mid=tuple((a+b)/2 for a,b in box);s,t=result(tuple((x,x) for x in mid))
            if s==t and s==target:
                self.witness=[str(x) for x in mid];return target
            i=max(range(len(box)),key=lambda j:box[j][1]-box[j][0])
            a,b=box[i]
            if a==b:raise U.Unsupported('unclosed point')
            m=(a+b)/2
            for region in ((a,m),(m,b)):
                self.m.pay('box_partition');agenda.append(box[:i]+(region,)+box[i+1:])
        return not target

def derive_box(d,cap,deadline):
    m=U.Meter(cap,deadline)
    try:
        k=RealBox(m);value=k.solve(R.decode(d['term']),d['parameters'])
        c=dict(kind='v187_real_box_program',task_digest=M.digest(d),value=R.encode(value),paid=m.paid,counts=dict(m.count),regions=k.nodes,closures=k.closures,witness=k.witness)
        return dict(status='certified_exact',certificate=c,paid=m.paid,answer=E.norm(value))
    except (U.Unsupported,U.Stop,K.Invalid,ValueError,TypeError,ArithmeticError,KeyError,IndexError,RecursionError) as ex:
        return dict(status='unresolved',reason=str(ex),paid=m.paid,counts=dict(m.count))
def verify_box(d,c,cap,deadline):
    if c['kind']!='v187_real_box_program' or c['task_digest']!=M.digest(d) or c['paid']>cap:raise K.Invalid('foreign real box proof')
    r=derive_box(d,c['paid'],deadline)
    if r.get('certificate')!=c:raise K.Invalid('real box replay mismatch')
    return R.decode(c['value']),r['paid']
