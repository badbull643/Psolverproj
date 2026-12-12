"""Exploratory reusable operations with one argument, charged after expansion."""
from study import *
from exact import evaluate
from collections import defaultdict
def build(steps,j):
    if j==0:return 'T'
    op,a,b,_=steps[j-1]
    return (op,build(steps,a)) if b is None else ('&',build(steps,a),build(steps,b))
def size(t):
    return 0 if isinstance(t,str) else 1+sum(size(x) for x in t[1:])
def contexts(t):
    yield 'X'
    if not isinstance(t,str):
        for j in range(1,len(t)):
            for u in contexts(t[j]):yield t[:j]+(u,)+t[j+1:]
def pieces(t):
    if not isinstance(t,str):
        yield t
        for v in t[1:]:yield from pieces(v)
def normal(t):
    if isinstance(t,str):return t
    if t[0]!='&':return t[0],normal(t[1])
    return ('&',*sorted(map(normal,t[1:]),key=str))
def learn():
    counts=defaultdict(set)
    for i,r in enumerate(json.load(open('development.json'))):
        D=r['results']['none']
        for step,_ in D['first'].values():
            for sub in pieces(build(D['steps'],step)):
                for term in contexts(sub):
                    if 2<=size(term)<=6 and '&' in str(term):
                        counts[normal(term)].add(i)
    order=sorted(counts,key=lambda u:(-len(counts[u]),size(u),str(u)))
    return [[t,len(counts[t])] for t in order[:12]]
def macros(M,C,reuse=True):
    D=Library(M);D.begin([])
    def apply(t,x):
        if t=='X':return x
        if t=='T':return D.F
        return D.do(t[0],*(apply(y,x) for y in t[1:]))
    seen={D.F};q=deque([D.F])
    while q and len(D.steps)<128:
        x=q.popleft()
        for op in 'AB':D.do(op,x)
        if reuse or x==D.F:
            for t in C:
                if len(D.steps)>=128:break
                apply(t,x)
        for t in D.db:
            if t not in seen:q.append(t);seen.add(t)
    D.steps=D.steps[:128]
    return D
def lift(k,r):
    edges=[];n=2
    def add(x,y,a):edges.append((x,y,a))
    x,y=1,0;add(x,y,r.randrange(2))
    term=('AB'[edges[0][2]],'T')
    for j in range(k):
        c=r.randrange(2);a=r.randrange(2);u,v,w,g,h=range(n,n+5);n+=5
        add(u,x,c);add(u,0,1-c);add(v,y,c);add(v,0,1-c);add(w,x,c)
        add(g,u,a);add(h,v,a);add(h,w,a)
        x,y=g,h
        term=('AB'[a],('&',('AB'[c],term),('AB'[1-c],'T')))
    p=r.sample(range(n),n);M=[[0]*n for _ in range(2)]
    for i,j,a in edges:M[a][p[i]]|=1<<p[j]
    return M,p[x],p[y],term
def fresh():
    r=Random(540004)
    for _ in range(64):
        yield 0,[[sum(1<<j for j in range(10) if r.random()<.165) for x in range(10)] for _ in range(2)],None
    r=Random(540005)
    for k in range(1,7):
        for i in range(8):
            M,x,y,t=lift(k,r)
            U,h,c=evaluate(M,t)
            assert x in U and y not in U and c==1+4*k and h==k
            yield k,M,tuple(sorted([x,y]))
def test():
    C=[t for t,n in json.load(open('macros.json'))]
    rows=[];rng=Random(540006);times=Counter()
    for d,M,pair in fresh():
        e=reference(M);paths=trace_family(M);P=simulation(M)
        H=[(a,b) for a,b in e if ((a,b) not in P or (b,a) not in P) and all((v>>a&1)==(v>>b&1) for v in paths)]
        if d:assert pair in H
        goals=[pair] if d else H
        scores={}
        for k,fn in [('fixed',lambda:macros(M,C,False)),('reuse',lambda:macros(M,C)),
            ('shuffle',lambda:macros(M,rng.sample(C,len(C)))),('none',lambda:synth(M,[])),
            ('semantic',lambda:enumerate_cost(M)[0])]:
            t=clock();D=fn();times[k]+=clock()-t
            cost=audit(M,D)
            hits=[]
            for x,y in goals:
                j=next((j for j,step in enumerate(D.steps,1) if (step[-1]>>x^step[-1]>>y)&1),None)
                if j and d:assert cost[j]>=1+4*d
                hits.append([j,cost[j],build(D.steps,j)] if j else None)
            scores[k]=hits
        rows.append(dict(M=M,depth=d,goals=goals,scores=scores))
    for d in range(7):
        block=[r for r in rows if r['depth']==d]
        print(d,len(block),sum(len(x['goals']) for x in block),{k:[sum(bool(h and h[0]<=b) for r in block for h in r['scores'][k]) for b in [32,128]] for k in scores})
    save('followup.json',rows);save('macro_ns.json',times)
if __name__=='__main__':
    if sys.argv[1]=='train':save('macros.json',learn())
    else:test()
