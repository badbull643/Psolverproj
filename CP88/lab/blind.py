"""Finite whole-program search. No calls to equality search or conversion search."""
from itertools import product
from lab import Arena,make,raw,match,subst,put
from primitive import proposals,execute,licensed,open_body,validate,verify,require

def domains(p):
    a=Arena()
    # Share one positional program across premises and conclusion.
    codes=[(j,code) for j,law in enumerate(p['laws'])
           for _,code in proposals(a,make(a,law),make(a,p['facts'][0]))]
    actions=list(product(range(len(p['facts'])+len(p['eq'])),(0,1),((),(0,),(1,))))
    names=['@'+str(i) for i in range(len(p['facts']))]
    def ops(t):
        if isinstance(t,list):
            if len(t)==3:
                yield t[0]
            for child in t[1:]:
                yield from ops(child)
    # All binary operation symbols in supplied equality laws.
    symbols=dict.fromkeys(op for pair in p['eq'] for term in pair for op in ops(term))
    witnesses=names+[[op,x,y] for op in symbols for x in names for y in names]
    return codes,actions,witnesses

def stream(indices,actions,witnesses,depth):
    for n in range(depth+1):
        for i in indices:
            for path in product(actions,repeat=n):
                for w in range(len(witnesses)):
                    yield i,path,w

def checker(p,ds):
    """Private memoization changes evaluation cost only. Exposes no failing prefix."""
    validate(p)
    codes,_,ws=ds
    a=Arena()
    compiled={}
    def prepare(i):
        j,code=codes[i]
        law=p['laws'][j]
        routes=[]
        eqs=[]
        for k,s in enumerate(p['facts']+[p['goal']]):
            out=execute(law,s,code)
            require(licensed(law,s,out))
            routes.append(dict(index=j,code=code,out=out))
            eqs.append(open_body(out,'@'+str(k) if k<len(p['facts']) else '?answer'))
        start,goal=eqs.pop()
        require('?answer' not in str(start) and '?answer' in str(goal))
        return routes,make(a,start),make(a,goal),[(make(a,l),make(a,r)) for l,r in eqs+p['eq']]
    def ready(i):
        if i not in compiled:
            try:
                compiled[i]=prepare(i)
            except ValueError:
                compiled[i]=None
        return compiled[i] is not None
    def play(i,path):
        routes,t,goal,rules=compiled[i]
        steps=[]
        for j,rev,pos in path:
            x=t
            for k in pos:
                if k>=len(x.args):
                    return None
                x=x.args[k]
            env={}
            if not match(rules[j][rev],x,env):
                return None
            t=put(a,t,pos,subst(a,rules[j][1-rev],env))
            steps.append([j,rev,list(pos),raw(t)])
        return t,goal,steps
    last=None
    result=None
    def accepts(program):
        nonlocal last,result
        i,path,w=program
        if not ready(i):
            return False
        if last!=(i,path):
            result=play(i,path)
            last=(i,path)
        if result is None:
            return False
        t,goal,steps=result
        if t is not subst(a,goal,{'?answer':make(a,ws[w])}):
            return False
        cert=dict(routes=compiled[i][0],proof=dict(steps=steps,witness={'?answer':ws[w]}))
        verify(p,cert)
        return True
    # ready is given only to the staged control. Materialize after acceptance.
    def record(program):
        require(accepts(program))
        i,path,w=program
        return dict(routes=compiled[i][0],proof=dict(steps=result[2],witness={'?answer':ws[w]}))
    return accepts,ready,record

def first(candidates,accepts,cap):
    n=0
    for item in candidates:
        if n==cap:
            break
        n+=1
        if accepts(item):
            return item,n
    return None,n

def search_panel(p,staged=False,depth=3,cap=3000000,saved=()):
    ds=domains(p)
    codes,actions,ws=ds
    accepts,ready,record=checker(p,ds)
    tried=0
    for code,path,w in saved:
        tried+=1
        if code in codes and w in ws and all(x in actions for x in path):
            program=(codes.index(code),path,ws.index(w))
            if accepts(program):
                return dict(cached=tried,conversion=0,whole=0,program=[code,path,w],proof=record(program))
    idx=range(len(codes))
    conversion=0
    if staged:
        i,conversion=first(idx,ready,cap)
        idx=[] if i is None else [i]
    hit,n=first(stream(idx,actions,ws,depth),accepts,cap-conversion)
    out=dict(cached=tried,conversion=conversion,whole=n,program=None)
    if hit is not None:
        i,path,w=hit
        out.update(program=[codes[i],path,ws[w]],proof=record(hit))
    return out
