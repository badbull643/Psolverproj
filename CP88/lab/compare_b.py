"""A structural B comparison using CP85 unchanged on arity-safe tags."""
from functools import lru_cache
from itertools import permutations
from lab import Arena,make
from psolve.b_rebuild import unify,fill,selectors
from primitive import require,verify
from blind import checker

def encode(b):
    # Disjoint labels even for atom 1, True and '1'. Keep operator children.
    tag=repr((b.kind,len(b.children),type(b.atom).__name__,b.atom))
    return (tag,*map(encode,b.children))

def compare(a,x,y):
    l,r=encode(x),encode(y)
    shape,ports=unify(l,r)
    paths=tuple(selectors(l,r))
    for i,t in enumerate((l,r)):
        require(fill(shape,[p[i] for p in ports])==t)
    # Include the actual differing B objects. Selector indices in CP85 start at 1.
    def child(b,path):
        for n in path:
            b=b.children[n-1]
        return b
    pairs=[(child(x,k),child(y,k)) for k in paths]
    forward,reverse={},{}
    conflicts=[]
    def inspect(u,v,path):
        if u.children and v.children and u.kind==v.kind and len(u.children)==len(v.children):
            for i,(x1,y1) in enumerate(zip(u.children,v.children),1):
                inspect(x1,y1,path+(i,))
        else:
            fx=forward.setdefault(u,v)
            ry=reverse.setdefault(v,u)
            if fx is not v or ry is not u:
                conflicts.append(path)
    inspect(x,y,())
    return a.call('comparison',x,y,a.datum(shape),
        a.seq(*(a.call('difference',a.datum(path),u,v) for path,(u,v) in zip(paths,pairs))),
        a.datum(tuple(conflicts)))

def interface(a,p):
    return a.call('problem',a.seq(*(make(a,x) for x in p['facts'])),make(a,p['goal']))

def score_factory(a,report,p):
    # Execute the common template on a pair of candidate subtrees.
    shape=a.value(report.args[2])
    _,_,inputs,output=shape
    ports=inputs[1:]
    facts=[encode(make(a,s)) for s in p['facts']]
    goal=encode(make(a,p['goal']))
    work=[0,0]
    def align(pattern,value,bindings):
        work[0]+=1
        if pattern[0]=='hole':
            return int(bindings.setdefault(pattern[1],value)!=value)
        if pattern[0]!=value[0]:
            return 1
        return sum(align(u,v,bindings) for u,v in zip(pattern[1:],value[1:],strict=True))
    @lru_cache(None)
    def build(tree):
        work[1]+=1
        if type(tree)==int:
            return facts[tree],0
        env={}
        cost=0
        for slot,sub in zip(ports,tree,strict=True):
            term,n=build(sub)
            cost+=n+align(slot,term,env)
        try:
            return fill(output,env),cost
        except KeyError:
            return ('unknown',),cost+1
    def score(t):
        term,cost=build(t)
        return cost+align(term,goal,{})
    return score,work

def trees(order):
    if len(order)==1:
        yield order[0]
    for k in range(1,len(order)):
        for left in trees(order[:k]):
            for right in trees(order[k:]):
                yield left,right

def placements(n):
    for size in range(2,n+1):
        for order in permutations(range(n),size):
            yield from trees(order)

def inline(program,tree,n):
    # Replace a premise use with the child's whole trace at the same address.
    # Compose the corresponding witness by simultaneous substitution.
    _,path,w=program
    if type(tree)==int:
        return ((tree,0,()),),'@'+str(tree)
    parts=[inline(program,x,n) for x in tree]
    def replace(t):
        if isinstance(t,list):
            return [t[0],*map(replace,t[1:])]
        if t.startswith('@'):
            return parts[int(t[1:])][1]
        return t
    actions=[]
    for j,rev,pos in path:
        if j>=len(parts):
            actions.append((j-len(parts)+n,rev,pos))
        else:
            sub=parts[j][0]
            for rule,direction,site in reversed(sub) if rev else sub:
                actions.append((rule,direction^rev,pos+site))
    return tuple(actions),replace(w)

def solve(a,report,program,p,ranked,cap=32):
    n=len(p['facts'])
    stream=placements(n)
    work=[0,0]
    scored=0
    if ranked:
        score,work=score_factory(a,report,p)
        stream=sorted(stream,key=score)
        scored=len(stream)
    witnesses=[]
    accepts,_,record=checker(p,([program[0]],(),witnesses))
    out=dict(scored=scored,visits=work[0],subtrees=work[1],checks=0,proof=None)
    for tree in stream:
        if out['checks']>=cap:
            break
        path,w=inline(program,tree,n)
        args=(0,path,len(witnesses))
        witnesses.append(w)
        out['checks']+=1
        if accepts(args):
            proof=record(args)
            verify(p,proof)
            out.update(proof=proof,tree=tree,path=path,witness=w)
            break
    return out
