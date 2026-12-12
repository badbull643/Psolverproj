from random import Random
from itertools import permutations,product
def layout(k):
    if k=='pick':return 3,[1,2,4]
    if k=='match':
        return 3,[sum(1<<(3*i+j) for i,j in enumerate(q)) for q in permutations(range(3))]
    # source 0, three middle vertices, target 4
    return 5,[(1<<i)|(1<<(5*i+4)) for i in (1,2,3)]
def coords(w):
    while w:
        b=w&-w;yield b.bit_length()-1;w-=b
def mix(L,R):
    L=list(L)
    if len(L)<2:return L
    for _ in range(6*len(L)):
        i,j=R.sample(range(len(L)),2)
        L[i]=(L[i][0]^L[j][0],L[i][1]^L[j][1])
    R.shuffle(L);return L
def make(kind,n,p,mode,seed):
    R=Random(seed);size,objects=layout(kind);U=0
    for w in objects:U|=w
    # invertible presentation of measurements
    forms=[a for a,t in mix([(1<<i,0) for i in range(n)],R)]
    X=forms[:p];q=forms[p:]
    ops=sorted(objects)
    if kind=='path':options=[w&-w for w in objects]
    else:options=[1<<i for i in range(3)]
    R.shuffle(options)
    def act(v):return sumxor([X[i] for i in coords(v)])
    def add(lost,eq,secret=None):
        # A latent guard disallows the resource on some, possibly not all, completions.
        a=R.choice(q) if secret is None else q[0]
        eq=[(act(j),v) for j,v in eq]+[(a,R.randrange(2) if secret is None else secret)]
        terms.append((lost,mix(eq,R)))
    def rnd():return R.randrange(1,1<<p)
    u=rnd()
    while (v:=rnd())==u:pass
    terms=[]
    if mode=='constant':
        for a in options[:2]:add(a,[(rnd(),0)])
    if mode in ('three','local'):
        if mode=='local':u,v=R.sample([1<<i for i in range(p)],2)
        for a,(c,d) in zip(options,[(0,0),(0,1),(1,0)]):add(a,[(u,c),(v,d)])
    if mode=='hidden':
        for j,a in enumerate(options):add(a,[],j%2)
    if mode=='empty':
        for a in options:add(a,[(u,1)],1)
    if mode=='needtwo':
        for j,(c,d) in enumerate(product(range(2),repeat=2)):
            for i,a in enumerate(options):
                if i!=j%3:add(a,[(u,c),(v,d)])
    if mode=='switch':
        s,t,h=[1<<i for i in R.sample(range(p),3)]
        for j in (0,1):
            for b in (0,1):
                for i,a in enumerate(options):
                    if i!=j+b:add(a,[(s,j),(t if j else h,b)])
    if mode=='mixed':
        # arbitrary disjoint cells with overlapping sets of permitted objects
        w=R.randrange(1,(1<<p)-3)
        for a in sorted((u,v,u^v)):w+=int(w>=a)
        for a,b,c in product(range(2),repeat=3):
            K=R.sample(ops,R.choice([1,2,2]));A=0
            for obj in K:A|=obj
            if U^A:add(U^A,[(u,a),(v,b),(w,c)])
    if mode=='sparse':
        for i,a in enumerate(options):
            cond=[(1<<j,(i>>j)&1) for j in range(p)]
            add(a,cond)
    if mode=='overlap':
        for _ in range(2*p):
            add(1<<R.choice(list(coords(U))),[(rnd(),R.randrange(2)) for j in range(3)])
    # include redundant and inconsistent triggers
    if seed%2==0:terms.append(terms[0])
    terms.append((U,[(q[-1],1),(q[-1],0)]))
    R.shuffle(terms)
    return [kind,size,n,X,U,terms]
def sumxor(V):
    a=0
    for x in V:a^=x
    return a
def bank():
    for g,(n,p) in enumerate([(7,4),(9,5),(10,6),(64,24)]):
        for i,k in enumerate(('pick','match','path')):
            for j,mode in enumerate(('constant','three','local','hidden','empty','needtwo','switch','mixed','sparse','overlap')):
                seed=720000+1000*g+100*i+j
                yield f'{k}_{mode}_{p}',make(k,n,p,mode,seed)
