"""Paid exact interpretation of portable terms, including dynamic finite
domains, short-circuit conditions and partial operations on valid rows.
Semantic escape from a representation compiler's inability, not a method
family. No infinite-domain enumeration or inexact arithmetic admitted."""
import itertools,math,operator,time
from fractions import Fraction
from . import mission as M, reasoning as R, terms as T, spaces as SP, residual_unified as U, program_kernel as K

class Finite:
    def __init__(self,produce):self.produce=produce

class Interpreter:
    def __init__(self,m):self.m=m
    def each(self,d):
        if isinstance(d,Finite):it=d.produce()
        elif type(d) in (tuple,frozenset,str,range):it=iter(d)
        else:raise U.Unsupported('not finite enumerable')
        for v in it:self.m.pay('literal_row');yield v
    def bag(self,d):return tuple(self.each(d))
    def domain(self,o,x):
        if o=='dom_integers':
            a,b=x
            if type(a) is not int or type(b) is not int:raise U.Unsupported('nonfinite integer domain')
            return range(a,b+1)
        if o=='dom_reals':raise U.Unsupported('real domain')
        if o=='dom_cells':
            r,c=x;return Finite(lambda:itertools.product(range(1,r+1),range(1,c+1)))
        if o=='dom_tuples':vs=[self.bag(d) for d in x];return Finite(lambda:itertools.product(*vs))
        if o=='dom_sequences':
            d,n=x;vs=self.bag(d);self.m.pay('literal_coordinates',n);return Finite(lambda:itertools.product(vs,repeat=n))
        if o=='dom_permutations':
            vs=self.bag(x[0]);return Finite(lambda:itertools.permutations(vs))
        if o=='dom_subsets':
            vs=self.bag(x[0]);n=x[1];return Finite(lambda:(frozenset(c) for r in ([n] if n is not None else range(len(vs)+1)) for c in itertools.combinations(vs,r)))
        if o in ('dom_functions','dom_colourings'):
            keys=self.bag(x[0]);vs=self.bag(x[1] if o=='dom_functions' else range(x[1]))
            return Finite(lambda:(SP.FrozenMap(zip(keys,v)) for v in itertools.product(vs,repeat=len(keys))))
        raise U.Unsupported('domain operation '+o)
    def eval(self,t,env):
        self.m.pay('literal_node');o=t.op;a=t.args
        if o=='const':return a[0]
        if o in ('var','param'):return env[a[0]]
        if o=='and':return bool(self.eval(a[0],env)) and bool(self.eval(a[1],env))
        if o=='or':return bool(self.eval(a[0],env)) or bool(self.eval(a[1],env))
        if o=='if':return self.eval(a[1] if self.eval(a[0],env) else a[2],env)
        if o in T.BINDERS:
            b,d,*rest=a;name=b.args[0];dom=self.eval(d,env);e=dict(env)
            if o=='count':acc=0
            elif o=='total':acc=0
            elif o in ('minimum','maximum'):acc=None
            elif o in ('image','setof'):acc=set()
            elif o=='forall':acc=True
            elif o=='exists':acc=False
            for x in self.each(dom):
                e[name]=x
                if o=='image':acc.add(self.eval(rest[0],e));continue
                c=bool(self.eval(rest[-1],e))
                if o=='forall' and not c:return False
                if o=='exists' and c:return True
                if not c:continue
                if o=='count':acc+=1
                elif o=='setof':acc.add(x)
                elif o=='total':acc+=self.eval(rest[0],e)
                elif o in ('minimum','maximum'):
                    v=self.eval(rest[0],e);acc=v if acc is None else (min(acc,v) if o=='minimum' else max(acc,v))
            return frozenset(acc) if o in ('image','setof') else acc
        x=[self.eval(u,env) for u in a]
        if o.startswith('dom_'):return self.domain(o,x)
        if o=='index':v=x[0][x[1]]
        elif o=='card':v=len(x[0])
        elif o=='singleton':v=frozenset(x)
        elif o=='member':
            if isinstance(x[1],range):v=type(x[0]) in (int,Fraction) and x[0] in x[1]
            elif isinstance(x[1],Finite):v=any(x[0]==j for j in self.each(x[1]))
            else:v=x[0] in x[1]
        else:v=K.fn(o,x)
        if type(v) in (float,complex):raise U.Unsupported('inexact arithmetic')
        return v
def derive(d,cap,deadline):
    m=U.Meter(cap,deadline)
    try:
        v=Interpreter(m).eval(R.decode(d['term']),d['parameters'])
        if type(v) not in (int,bool,Fraction):raise U.Unsupported('not scalar exact answer')
        cert=dict(kind='v186_literal_program',task_digest=M.digest(d),value=R.encode(v),paid=m.paid,counts=dict(m.count))
        return dict(status='certified_exact',certificate=cert,paid=m.paid,counts=dict(m.count))
    except (U.Unsupported,U.Stop,ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError) as ex:
        return dict(status='unresolved',reason=str(ex),paid=m.paid,counts=dict(m.count))
def verify(d,c,cap,deadline):
    r=derive(d,cap,deadline)
    if r.get('certificate')!=c:raise K.Invalid('literal replay mismatch')
    return R.decode(c['value']),r['paid']
