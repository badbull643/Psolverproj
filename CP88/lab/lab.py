"""B equality trial. The only inference is a supplied equality in context."""
import sys
from pathlib import Path
for p in Path(__file__).resolve().parents:
    if (p/'CP85/full_engine/psolve/base_objects.py').exists():
        sys.path.insert(0,str(p/'CP85/full_engine'))
        break
from psolve.base_objects import Arena
from collections import deque
from heapq import heappush, heappop


def make(a,x):
    return a.atom(x) if isinstance(x,str) else a.call(x[0],*(make(a,t) for t in x[1:]))


def raw(x):
    return x.atom if x.kind=='atom' else [x.op,*map(raw,x.args)]


def hole(x):
    return x.kind=='atom' and x.atom.startswith('?')


def match(form,obj,env):
    if hole(form):
        return env.setdefault(form.atom,obj) is obj
    if form.kind=='atom':
        return form is obj
    return form.op==obj.op and len(form.args)==len(obj.args) and all(
        match(u,v,env) for u,v in zip(form.args,obj.args))


def subst(a,x,env):
    if hole(x):
        return env[x.atom]
    if x.kind=='atom':
        return x
    return a.call(x.op,*(subst(a,c,env) for c in x.args))


def sites(t,path=()):
    yield path,t
    for i,c in enumerate(t.args):
        yield from sites(c,path+(i,))


def put(a,t,path,u):
    if not path:
        return u
    cs=list(t.args)
    i=path[0]
    cs[i]=put(a,cs[i],path[1:],u)
    return a.call(t.op,*cs)


def gaps(t,g,path=(),env=None):
    if env is None:
        env={}
    if hole(g):
        g=env.setdefault(g.atom,t)
    if t is g:
        return []
    if not t.op or t.op!=g.op or len(t.args)!=len(g.args):
        return [(path,t,g)]
    return [z for i,(x,y) in enumerate(zip(t.args,g.args)) for z in gaps(x,y,path+(i,),env)]


def mass(t):
    return 1+sum(map(mass,t.args))


def distance(t,g):
    return sum(mass(x)+mass(y) for _,x,y in gaps(t,g))


def search(case,mode,cap,rule_order=None):
    a=Arena()
    start,target=make(a,case['start']),make(a,case['goal'])
    rules=[(make(a,l),make(a,r)) for l,r in case['rules']]
    numbered=list(enumerate(rules))
    if rule_order is not None:
        numbered=[numbered[i] for i in rule_order]
    fifo=deque()
    heap=[]
    seen={}
    expanded=set()
    work=0
    attempts=0
    def add(t,history):
        if t in seen:
            return
        seen[t]=history
        fifo.append(t)
        if mode!='breadth':
            heappush(heap,(distance(t,target),len(seen),t))
    add(start,[])
    while len(expanded)<len(seen) and work<cap:
        use_fifo=mode=='breadth' or (mode=='fair' and work%3==2)
        while True:
            t=fifo.popleft() if use_fifo else heappop(heap)[2]
            if t not in expanded:
                break
        expanded.add(t)
        work+=1
        env={}
        if match(target,t,env):
            return dict(steps=seen[t],witness={k:raw(v) for k,v in env.items()},
                        expansions=work,attempts=attempts)
        for path,obj in sites(t):
            for j,(l,r) in numbered:
                for rev,(src,dst) in enumerate(((l,r),(r,l))):
                    attempts+=1
                    env={}
                    if not match(src,obj,env):
                        continue
                    v=put(a,t,path,subst(a,dst,env))
                    if v in seen or (mode=='strict' and distance(v,target)>=distance(t,target)):
                        continue
                    add(v,seen[t]+[[j,rev,list(path),raw(v)]])
    return dict(steps=None,expansions=work,attempts=attempts)


def audit(case,record):
    """Different representation, local before/after check. No search calls."""
    def check(ok):
        if not ok:
            raise ValueError('invalid proof')
    def check_form(form,actual,bindings):
        todo=[(form,actual)]
        while todo:
            p,t=todo.pop()
            if isinstance(p,str):
                if p.startswith('?'):
                    check(bindings.setdefault(p,t)==t)
                else:
                    check(p==t)
            else:
                check(type(t)==list and len(p)==len(t) and t[0]==p[0])
                todo.extend(zip(p[1:],t[1:]))
    prev=case['start']
    for j,rev,path,nxt in record['steps']:
        check(type(j)==int and 0<=j<len(case['rules']) and rev in (0,1))
        left,right=prev,nxt
        for k in path:
            check(type(k)==int and type(left)==type(right)==list and 0<=k<len(left)-1)
            check(left[:k+1]==right[:k+1] and left[k+2:]==right[k+2:])
            left,right=left[k+1],right[k+1]
        bind={}
        check_form(case['rules'][j][rev],left,bind)
        check_form(case['rules'][j][1-rev],right,bind)
        prev=nxt
    bind={}
    check_form(case['goal'],prev,bind)
    check(record['witness']==bind)
