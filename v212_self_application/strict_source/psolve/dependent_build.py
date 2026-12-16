"""V192 solve/subtask/name and V204 dependent dispatch, over strict B records.

Only structural record projection, naming, tuple construction and the existing
checked-return scope constructor are admitted. A construction result is never
a mathematical proof. Every request is checked by the common TaskRuntime.
"""
from . import base_objects as O, scoped_proof as C
from .program_kernel import Invalid

MAX_STEPS=8
MAX_DEPTH=8

def parts(a,t):
    anchor,steps,out=O.need(t,'task/build',3)
    O.need(anchor,'task/prove',2);C.validate_task(a,anchor)
    if steps.kind!='tuple' or not 1<=len(steps.args)<=MAX_STEPS:
        raise Invalid('construction step bound')
    for i,expr in enumerate(steps.args):validate(expr,i)
    validate(out,len(steps.args))
    return anchor,steps.args,out

def validate(e,n,depth=0):
    if depth>=MAX_DEPTH:raise Invalid('construction expression depth')
    if e.op=='build/literal':O.need(e,'build/literal',1);return
    if e.op=='build/ref':
        i,=O.need(e,'build/ref',1)
        if type(i.atom) is not int or not 0<=i.atom<n:raise Invalid('construction forward or foreign register')
        return
    if e.op=='build/project':
        x,i=O.need(e,'build/project',2)
        if type(i.atom) is not int or not 0<=i.atom<MAX_STEPS:raise Invalid('construction projection index')
        validate(x,n,depth+1);return
    if e.op=='build/tuple':
        xs,=O.need(e,'build/tuple',1)
        if xs.kind!='tuple' or len(xs.args)>MAX_STEPS:raise Invalid('construction tuple bound')
        for x in xs.args:validate(x,n,depth+1)
        return
    if e.op in ('build/name','build/subtask'):
        x,=O.need(e,e.op,1);validate(x,n,depth+1);return
    if e.op=='build/return-request':
        t,x,named=O.need(e,e.op,3);O.need(t,'task/return',2)
        validate(x,n,depth+1);validate(named,n,depth+1);return
    raise Invalid('unsupported structural construction expression')

def checked(r,memo):
    t,v,p=O.need(r,'task/result',3)
    if memo.get(t) is not r:raise Invalid('construction operand not a checked record')
    return t,v,p

def resolve(a,m,e,rows,memo):
    if m is not None:m.pay('B_construct_expression')
    if e.op=='build/literal':return e.args[0]
    if e.op=='build/ref':return rows[e.args[0].atom]
    if e.op=='build/project':
        x=resolve(a,m,e.args[0],rows,memo);i=e.args[1].atom
        if x.kind not in ('apply','tuple') or i>=len(x.args):raise Invalid('construction projection absent')
        return x.args[i]
    if e.op=='build/tuple':return a.seq(*(resolve(a,m,x,rows,memo) for x in e.args[0].args))
    if e.op=='build/name':
        t,v,_=checked(resolve(a,m,e.args[0],rows,memo),memo)
        return a.call('task/name',a.call('claim',t,v))
    if e.op=='build/subtask':
        return a.call('task/subtask',resolve(a,m,e.args[0],rows,memo))
    if e.op=='build/return-request':
        t,x,named=e.args
        # Both the exact checked lift and its checked name must exist.
        first=resolve(a,m,x,rows,memo);lift,v,_=checked(first,memo)
        nt,nv,np=checked(resolve(a,m,named,rows,memo),memo)
        claim=a.call('claim',lift,v)
        if nt is not a.call('task/name',claim) or nv is not a.call('definition/checked',claim) or np is not a.call('proof/task-dependency',first):
            raise Invalid('construction name not bound to lift')
        return C.return_request(a,t,first)
    raise Invalid('unsupported construction expression')

def request_expr(a,m,e,rows,memo):
    q=resolve(a,m,e,rows,memo)
    leaf=q
    for _ in range(MAX_DEPTH):
        if leaf.op=='task/subtask':leaf,=O.need(leaf,'task/subtask',1)
        elif leaf.op=='task/name':
            claim,=O.need(leaf,'task/name',1);leaf,_=O.need(claim,'claim',2)
        elif leaf.op in ('task/prove','task/return','task/build'):return q
        else:raise Invalid('unsupported construction request type')
    raise Invalid('construction wrapper depth')

def prefix(a,m,t,rows,memo):
    _,steps,out=parts(a,t)
    if not isinstance(rows,tuple) or len(rows)>len(steps):raise Invalid('construction register count')
    for i,r in enumerate(rows):
        if m is not None:m.pay('B_construct_register')
        q=request_expr(a,m,steps[i],rows[:i],memo);bound,_,_=O.need(r,'task/result',3)
        if bound is not q or memo.get(q) is not r:raise Invalid('construction register is not exact checked dependency')
    return steps,out

def next_request(a,m,t,rows,memo):
    steps,_=prefix(a,m,t,rows,memo)
    if len(rows)==len(steps):return None
    return request_expr(a,m,steps[len(rows)],rows,memo)

def certificate(a,m,t,rows,memo):
    steps,out=prefix(a,m,t,rows,memo)
    if len(rows)!=len(steps):raise Invalid('unfinished structural construction')
    v=resolve(a,m,out,rows,memo)
    return a.call('evidence/checked-construction',t,a.seq(*rows),v)

def binding(a,m,t,p,memo):
    bound,rows,v=O.need(p,'evidence/checked-construction',3)
    if bound is not t or rows.kind!='tuple':raise Invalid('foreign construction evidence')
    if certificate(a,m,t,rows.args,memo) is not p:raise Invalid('construction result differs from execution')
    return a.call('result/checked-construction',v)

def return_plan(a,t):
    """Recover a real dependent recursive request from a blocked return task.

    Nested construction names its checked lift, returns that exact record and
    checked name. The outer continuation builds the actual return request
    from the nested output, not from precomputed proof/answer material.
    """
    original,lift=O.need(t,'task/return',2)
    def lit(x):return a.call('build/literal',x)
    def ref(i):return a.call('build/ref',a.atom(i))
    def pr(x,i):return a.call('build/project',x,a.atom(i))
    def tup(*xs):return a.call('build/tuple',a.seq(*xs))
    def name(x):return a.call('build/name',x)
    inner=a.call('task/build',original,a.seq(lit(lift),name(ref(0))),tup(ref(0),ref(1)))
    # task/result[1] -> result/checked-construction[0] -> tuple[0].
    lift_record=pr(pr(pr(ref(0),1),0),0)
    lift_name=pr(pr(pr(ref(0),1),0),1)
    q=a.call('build/return-request',t,lift_record,lift_name)
    return a.call('task/build',original,a.seq(lit(inner),q,name(ref(1))),tup(lift_record,ref(1),ref(2)))
