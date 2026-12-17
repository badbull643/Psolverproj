"""Synthetic multi-variable problems; only original terms enter solver.
Independent exact oracle uses finite enumeration, never the solver.
"""
import random,secrets,json,hashlib,sys,itertools
from fractions import Fraction as F
from pathlib import Path
from functools import reduce
from operator import add,sub,mul,truediv
OPS={'add':add,'sub':sub,'mul':mul,'div':truediv}
def t(op,*xs):return ['term',op,list(xs)]
def c(v):return t('const',['int',int(v)])
def var(k):return t('var',['str',k])
def rat(x):return c(x.numerator) if x.denominator==1 else t('div',c(x.numerator),c(x.denominator))
def val(z,env):
    op=z[1];a=z[2]
    if op=='const':return F(a[0][1])
    if op=='var':return F(env[a[0][1]])
    if op=='eq':return val(a[0],env)==val(a[1],env)
    if op=='and':return val(a[0],env) and val(a[1],env)
    return OPS[op](val(a[0],env),val(a[1],env))
def lin(r,xs):
    terms=[]
    for x in xs:
        k=r.randint(1,5)
        terms.append(x if k==1 else t('mul',c(k),x) if r.randrange(2) else t('mul',x,c(k)))
    z=reduce(lambda a,b:t('add',a,b),terms)
    if r.randrange(2):z=t('add',z,c(r.randint(2,17)))
    return z
def make(r,fam,xs,env):
    n=len(xs);x,y=xs[:2]
    def eq(z):return t('eq',z,rat(val(z,env)))
    if fam=='linear2':edges=[eq(lin(r,xs)) for _ in range(2)]
    elif fam=='linear2-both':
        edges=[]
        for _ in range(2):
            a,b=lin(r,xs),lin(r,xs[::-1]);gap=val(a,env)-val(b,env);edges.append(t('eq',a,t('add',b,rat(gap))))
    elif fam in ('chain3','cycle4'):
        edges=[eq(lin(r,[xs[i],xs[(i+1)%n]])) for i in range(n)]
    elif fam in ('dense3','dense4'):edges=[eq(lin(r,xs)) for _ in range(n)]
    elif fam=='triangular':edges=[eq(x),eq(lin(r,xs))]
    elif fam in ('cross-square','cross-rational'):
        if r.randrange(2):x,y=y,x
        shared=t('mul',y,y)
        if fam=='cross-rational':shared=t('div',t('add',shared,c(r.randint(2,13))),t('add',y,c(r.randint(3,17))))
        a,b=r.sample(range(1,5),2)
        edges=[eq(t('add',t('mul',c(a),x),shared)),eq(t('add',t('mul',c(b),x),shared)),eq(t('mul',x,y))]
    elif fam=='product-linear':
        p=t('mul',x,y);edges=[eq(p),eq(t('add',t('mul',c(r.randint(2,5)),p),t('mul',c(r.randint(1,5)),x)))]
    elif fam=='product-hard':edges=[eq(t('mul',x,y)),eq(lin(r,xs))]
    elif fam=='rational-section':
        z=t('div',t('add',t('mul',c(r.randint(2,5)),x),c(r.randint(3,11))),t('add',y,c(r.randint(3,9))))
        edges=[eq(z),eq(lin(r,xs))]
    else:raise ValueError(fam)
    r.shuffle(edges)
    edges=[t('eq',e[2][1],e[2][0]) if r.randrange(2) else e for e in edges]
    return reduce(lambda a,b:t('and',a,b),edges)
def solve_oracle(body,names,lo,hi):
    ws=[]
    for z in itertools.product(range(lo,hi+1),repeat=len(names)):
        try:
            if val(body,dict(zip(names,z))):ws.append(list(z))
        except ZeroDivisionError:pass
    return ws
def task(r,id,role,fam,negative=False):
    n=3 if fam in ('chain3','dense3') else 4 if fam in ('cycle4','dense4') else 2
    names=list('xyzw'[:n]);xs=list(map(var,names));hi=25 if n>=3 else 35
    while True:
        w=[r.randint(13,hi-2) for _ in names];env=dict(zip(names,w))
        body=make(r,fam,xs,env);lo,h=(4,9) if negative else (11,hi)
        ws=solve_oracle(body,names,lo,h)
        if negative and ws or not negative and (w not in ws or len(ws)>3):continue
        claim=body
        for x in reversed(xs):claim=t('exists',x,t('dom_integers',c(lo),c(h)),claim)
        return dict(id=id,role=role,mission=dict(schema='psolver-v185',kind='evaluate',parameters={},term=claim)),dict(id=id,family=fam,arity=n,truth=bool(ws),witnesses=ws,negative=negative)
def draw(seed):
    r=random.Random(seed);tasks=[];oracle=[]
    tr=['linear2','linear2-both','chain3','dense3','cycle4','cross-square','cross-square','cross-rational','product-linear','rational-section']
    te=['linear2','linear2-both','linear2-both','chain3','chain3','dense3','cycle4','cycle4','dense4','cross-square','cross-square','cross-rational','product-linear','rational-section','product-hard','triangular','linear2','cross-square']
    for role,fams in [('train',tr),('test',te)]:
        for i,fam in enumerate(fams):
            q,o=task(r,f'{role}-{i:02d}',role,fam,role=='test' and i>=len(fams)-2);tasks.append(q);oracle.append(o)
    return tasks,oracle
if __name__=='__main__':
    p=Path(sys.argv[1]);seed=secrets.randbits(128);tasks,oracle=draw(seed)
    def put(n,x):(p/n).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
    def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
    put('input.json',tasks);put('oracle.json',oracle);put('draw.json',dict(seed=seed,freeze=sha('freeze.json'),input=sha('input.json'),oracle=sha('oracle.json'),prior=sha('prior.json')))
