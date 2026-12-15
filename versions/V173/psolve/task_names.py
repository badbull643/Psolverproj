"""V148 finite typed composition of ordinary relational terms.

Input/output examples are observed task traces; no prefix action is in
the alphabet. The enumerator follows the old composition agenda's
cost-ordered compatible registers and observational quotient pattern.
Names use existing structural template matching/substitution (V143).
Only ordinary T operations are evaluated; no new T or proof kernel rule.
"""
from collections import defaultdict
from itertools import product
from hashlib import sha256
import heapq,time,json
from . import terms as T, reasoning as R, compose_agenda as A, symbolic_control as M

ROOTS={'requests':'rows','known':'facts','flag':'bool'}
OPS={
    'join_value':(('rows','facts','bool'),'rows'),
    'join_key':(('rows','facts'),'rows'),
    'difference':(('rows','rows'),'rows'),
    'intersection':(('rows','rows'),'rows'),
    'before_all':(('rows','rows'),'rows'),
    'before_any':(('rows','rows'),'rows'),
    'after_all':(('rows','rows'),'rows'),
    'after_any':(('rows','rows'),'rows'),
    'first':(('rows',),'rows'),
    'last':(('rows',),'rows'),
}

def type_of(expr):
    if type(expr) is str:return ROOTS[expr]
    ins,out=OPS[expr[0]]
    if tuple(type_of(x) for x in expr[1:])!=ins:raise ValueError('composition type')
    return out

def operation(op,args,serial=0):
    x,y=T.var('_row'+str(serial)),T.var('_other'+str(serial))
    d=args[0]
    if op=='join_value':q=T.exists(y,args[1],(x[1]==y[0])&(y[1]==args[2]))
    elif op=='join_key':q=T.exists(y,args[1],x[1]==y[0])
    elif op=='difference':q=~T.member(x,args[1])
    elif op=='intersection':q=T.member(x,args[1])
    elif op in ('before_all','before_any','after_all','after_any'):
        cmp=x[0]<y[0] if op.startswith('before') else y[0]<x[0]
        q=(T.forall if op.endswith('all') else T.exists)(y,args[1],cmp)
    elif op=='first':q=T.forall(y,d,x[0]<=y[0])
    elif op=='last':q=T.forall(y,d,y[0]<=x[0])
    else:raise ValueError('unknown operation')
    return T.setof(x,d,q)

def compile_expr(expr,bindings=None):
    type_of(expr);env={k:T.param('_'+k) for k in ROOTS} if bindings is None else bindings
    serial=0
    def visit(e):
        nonlocal serial
        if type(e) is str:return env[e]
        args=tuple(visit(x) for x in e[1:]);serial+=1
        return operation(e[0],args,serial)
    return visit(expr)

def env_of(example):
    return {'_requests':example[0],'_known':example[1],'_flag':example[2]}
def evaluate(expr,example):
    return T.fast(compile_expr(expr))(env_of(example))

def synthesize(examples,validation,cost_cap,trial_cap):
    """Cost-ordered observational quotient over finite samples.
    Each op evaluates its actual ordinary expression on registered
    input values. Validation is independent expansion over ALL examples.
    Failure at a finite cap is unknown, not a representability claim.
    """
    accepted=defaultdict(list);seen=set();observed=defaultdict(set);values={};heap=[];serial=0;trials=0;checks=0;dedup=0;tested=0;failed_matches=0
    target=tuple(e[3] for e in examples)
    fns={}
    for op,(ins,_) in OPS.items():
        keys=tuple('_arg'+str(i) for i in range(len(ins)))
        fns[op]=(keys,T.fast(operation(op,tuple(T.param(k) for k in keys))))
    def offer(e):
        nonlocal serial
        if e in seen:return
        cost=len(A.op_cost(e))
        if cost>cost_cap:return
        seen.add(e);serial+=1;heapq.heappush(heap,(cost,serial,e))
    def schedule(e,ty):
        for op,(ins,_) in OPS.items():
            for j,t in enumerate(ins):
                if t!=ty:continue
                for xs in product(*[(e,) if k==j else tuple(accepted[v]) for k,v in enumerate(ins)]):
                    offer((op,*xs))
    for k in ROOTS:offer(k)
    while heap and trials<trial_cap:
        cost,_,e=heapq.heappop(heap);trials+=1;ty=type_of(e)
        if type(e) is str:
            p={'requests':0,'known':1,'flag':2}[e];v=tuple(a[p] for a in examples)
        else:
            op,*xs=e;keys,fn=fns[op];v=tuple(fn(dict(zip(keys,args))) for args in zip(*(values[x] for x in xs)));checks+=len(v)
        if ty=='rows' and v==target:
            tested+=1;fn=T.fast(compile_expr(e))
            if all(fn(env_of(a))==a[3] for a in validation):
                return dict(expression=R.encode(e),cost=cost,trials=trials,operation_evaluations=checks,observational_duplicates=dedup,
                            matching_candidates=tested,failed_validation=failed_matches,generated=serial,stop='checked_match')
            failed_matches+=1
        if v in observed[ty]:dedup+=1;continue
        observed[ty].add(v);values[e]=v;accepted[ty].append(e);schedule(e,ty)
    return dict(expression=None,trials=trials,operation_evaluations=checks,observational_duplicates=dedup,
                matching_candidates=tested,failed_validation=failed_matches,generated=serial,stop='cutoff' if heap else 'exhausted')

def make_name(expr,support):
    """Content-addressed typed name using the same hole/matching pattern
    as older composition names. All roots become typed argument holes.
    No literal problem identifiers enter the template.
    """
    if type_of(expr)!='rows':raise ValueError('not row composition')
    holes=[]
    def visit(e):
        if type(e) is str:
            if e not in holes:holes.append(e)
            return ('arg',holes.index(e))
        return (e[0],*(visit(x) for x in e[1:]))
    template=visit(expr)
    body=dict(inputs=[ROOTS[k] for k in holes],output='rows',template=R.encode(template),actions=len(M.nodes(template)))
    name='task_fragment_'+sha256(A.canonical(body).encode()).hexdigest()[:20]
    return dict(name=name,body=body,bindings=holes,support=support)

class Names:
    """Read-only validated structural name registry for the task alphabet.
    Reuses V143 match/compress/replace_args without altering A.RULES.
    """
    def __init__(self,records):
        self.names={}
        for r in records:
            b=r['body'];name=r['name'];t=R.decode(b['template'])
            if name!='task_fragment_'+sha256(A.canonical(b).encode()).hexdigest()[:20] or name in self.names:raise ValueError('name identity')
            ins=tuple(b['inputs']);used=set()
            def ty(e):
                if type(e) is not tuple or not e:raise ValueError('template')
                if e[0]=='arg':
                    if len(e)!=2 or type(e[1]) is not int or not 0<=e[1]<len(ins):raise ValueError('hole')
                    used.add(e[1]);return ins[e[1]]
                i,o=OPS[e[0]]
                if tuple(ty(x) for x in e[1:])!=i:raise ValueError('type')
                return o
            if ty(t)!=b['output'] or used!=set(range(len(ins))) or len(M.nodes(t))!=b['actions'] or not 2<=b['actions']<=32:raise ValueError('name shape')
            self.names[name]=(ins,b['output'],t)
    def expand(self,e):
        if type(e) is str:return e
        op,*xs=e;xs=tuple(self.expand(x) for x in xs)
        if op in self.names:
            ins,out,t=self.names[op]
            if tuple(type_of(x) for x in xs)!=ins:raise ValueError('named inputs')
            z=M.replace_args(t,xs)
            if type_of(z)!=out:raise ValueError('named output')
            return z
        z=(op,*xs);type_of(z);return z

def named_query(name):
    reg=Names((name,));e=(name['name'],*name['bindings']);expanded=reg.expand(e)
    if M.compress(expanded,reg)!=e:raise ValueError('name expansion mismatch')
    return T.named(name['name'],compile_expr(expanded))
