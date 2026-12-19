"""Finite proposal experiment. The proposer never reads the logical connective."""
from collections import deque
from lab import Arena,make,raw,hole,sites,search,audit

def require(test):
    if not test:
        raise ValueError('rejected')

def proposals(a,law,statement,disable=None,limit=6000):
    # Extract a fragment, then replace one slot everywhere by a copied subtree.
    # No test for a successful match, truth, or even grammaticality here.
    pool=list(sites(statement))
    queue=deque()
    seen=set()
    for path,t in sites(law):
        if disable=='extract' and path:
            continue
        if t not in seen:
            seen.add(t)
            queue.append((t,[list(path)]))
    while queue and limit:
        t,code=queue.popleft()
        yield raw(t),code
        limit-=1
        if disable=='replace':
            continue
        for pos,v in sites(t):
            if not hole(v):
                continue
            for src,x in pool:
                if disable=='copy' and src:
                    continue
                def replace(u):
                    if u is v:
                        return x
                    return a.call(u.op,*map(replace,u.args)) if u.op else u
                y=replace(t)
                if y not in seen:
                    seen.add(y)
                    queue.append((y,code+[[list(pos),list(src)]]))

def at(t,path):
    for i in path:
        require(type(t)==list and type(i)==int and 0<=i<len(t)-1)
        t=t[i+1]
    return t

def execute(law,statement,code):
    t=at(law,code[0])
    for pos,src in code[1:]:
        v=at(t,pos)
        require(isinstance(v,str) and v.startswith('?'))
        x=at(statement,src)
        def sub(z):
            if isinstance(z,list):
                return [z[0],*map(sub,z[1:])]
            return x if z==v else z
        t=sub(t)
    return t

def licensed(law,s,out):
    # Generic root equivalence in either direction. No existential elimination.
    if len(law)!=3 or law[0]!='iff' or s==out:
        return False
    for left,right in (law[1:],law[:0:-1]):
        env={}
        def aligns(p,t):
            if isinstance(p,str):
                return env.setdefault(p,t)==t if p.startswith('?') else p==t
            return (type(t)==list and len(p)==len(t) and p[0]==t[0]
                    and all(aligns(x,y) for x,y in zip(p[1:],t[1:])))
        if aligns(left,s) and aligns(right,out):
            return True
    return False

def convert(laws,s,disable=None,cache=None):
    a=Arena()
    n=0
    for j,law in enumerate(laws):
        if cache is None:
            stream=proposals(a,make(a,law),make(a,s),disable)
        else:
            code=a.value(a.datum(cache))
            try:
                stream=[(execute(law,s,code),code)]
            except ValueError:
                continue
        for out,code in stream:
            n+=1
            if licensed(law,s,out):
                require(execute(law,s,code)==out)
                return dict(index=j,out=out,code=code),n
    return None,n

# Scoped fragment: closed input terms, one domain, total functions, one
# existential binder per equation represented by a fixed bound marker.
def validate(p):
    def term(t,allowed):
        if isinstance(t,str):
            require(t and (t[0] not in '?@#' or t in allowed))
            return {t}
        require(type(t)==list and len(t)>1 and type(t[0])==str and t[0])
        return set().union(*(term(x,allowed) for x in t[1:]))
    for s in p['facts']+[p['goal']]:
        term(s,set())
    for law in p['laws']:
        require(len(law)==3)
        for side in law[1:]:
            term(side,{'?x','?y','?z','#'})
    for l,r in p['eq']:
        slots={'?x','?y','?z'}
        require(term(l,slots)&slots==term(r,slots)&slots)

def open_body(body,name):
    require(type(body)==list and len(body)==2 and body[0]=='exists')
    eq=body[1]
    require(type(eq)==list and len(eq)==3 and eq[0]=='=')
    def fill(t):
        if isinstance(t,list):
            return [t[0],*map(fill,t[1:])]
        require(not t.startswith(('?','@')))
        return name if t=='#' else t
    return list(map(fill,eq[1:]))

def verify(p,c):
    validate(p)
    statements=p['facts']+[p['goal']]
    require(len(c['routes'])==len(statements))
    rules=[]
    for i,(s,r) in enumerate(zip(statements,c['routes'])):
        j=r['index']
        require(type(j)==int and 0<=j<len(p['laws']))
        law=p['laws'][j]
        require(execute(law,s,r['code'])==r['out'] and licensed(law,s,r['out']))
        rules.append(open_body(r['out'],'@'+str(i) if i<len(statements)-1 else '?answer'))
    start,target=rules.pop()
    require('?answer' not in str(start))
    audit(dict(start=start,goal=target,rules=rules+p['eq']),c['proof'])

def run(p,disable=None,seed=None):
    validate(p)
    routes=[]
    count=[]
    for s in p['facts']+[p['goal']]:
        r,n=convert(p['laws'],s,disable,seed)
        count.append(n)
        if not r:
            return None,count
        routes.append(r)
    eqs=[open_body(r['out'],'@'+str(i)) for i,r in enumerate(routes[:-1])]
    start,target=open_body(routes[-1]['out'],'?answer')
    require('?answer' not in str(start))
    proof=search(dict(start=start,goal=target,rules=eqs+p['eq']),'fair',64)
    if proof['steps'] is None:
        return None,count
    c=dict(routes=routes,proof=proof)
    verify(p,c)
    return c,count
