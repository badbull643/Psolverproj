"""Developer-authored synthetic graph grammar; exact oracle isolated from solver."""
import json,hashlib,random,secrets,sys,operator
from fractions import Fraction as F
from pathlib import Path
OPS={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'div':operator.truediv}
def term(op,*xs):return ['term',op,list(xs)]
def c(x):return term('const',['int',x])
X=term('var',['str','x'])
def val(t,w):
    op=t[1];a=t[2]
    if op=='const':return F(a[0][1])
    if op=='var':return F(w)
    if op=='eq':return val(a[0],w)==val(a[1],w)
    return OPS[op](val(a[0],w),val(a[1],w))
def rat(x):return c(x.numerator) if x.denominator==1 else term('div',c(x.numerator),c(x.denominator))
def walk(r,n,family='linear'):
    x=X
    for _ in range(n):
        h=r.choice(tuple(OPS));k=c(r.randint(2,37))
        rev=r.randrange(2) and (family!='linear' or h!='div')
        x=term(h,*( (k,x) if rev else (x,k) ))
    return x
def branched(r,n,family):
    l=walk(r,n,family);rr=walk(r,r.randint(1,n),family)
    h=r.choice(('add','sub')) if family=='linear' else r.choice(tuple(OPS))
    return term(h,l,rr)
def build(r,family,w):
    depth=r.randint(2,5)
    if family=='nested':return walk(r,depth,'linear'),None,depth
    if family=='branch':return branched(r,depth,'linear'),None,depth
    if family=='both':return branched(r,depth,'linear'),walk(r,r.randint(1,4),'linear'),depth
    if family=='rational':
        return branched(r,depth,'any'),walk(r,r.randint(1,3),'any') if r.randrange(2) else None,depth
    if family=='nonlinear':
        return term('mul',walk(r,r.randint(1,3),'linear'),walk(r,r.randint(1,3),'linear')),None,depth
    raise ValueError(family)
def task(r,id,role,family,negative):
    while True:
        w=r.randint(51,175);a,b,depth=build(r,family,w)
        try:
            target=val(a,w)
            if b is not None:
                diff=target-val(b,w);b=term('add',b,rat(diff))
            else:b=rat(target)
        except ZeroDivisionError:continue
        if target.numerator.bit_length()>96 or target.denominator.bit_length()>96:continue
        if r.randrange(2):a,b=b,a
        body=term('eq',a,b);lo,hi=(-30,10) if negative else (-200,200)
        ws=[]
        for x in range(lo,hi+1):
            try:
                if val(body,x):ws.append(x)
            except ZeroDivisionError:pass
        if negative and ws or not negative and w not in ws:continue
        if not negative and len(ws)>4:continue
        claim=term('exists',X,term('dom_integers',c(lo),c(hi)),body)
        return dict(id=id,role=role,mission=dict(schema='psolver-v185',kind='evaluate',parameters={},term=claim)),dict(id=id,family=family,depth=depth,truth=bool(ws),witnesses=ws,negative=negative)
def draw(seed):
    r=random.Random(seed);tasks=[];oracle=[]
    train=['branch','both','nested','branch','both','rational','branch','both','nested','nonlinear','rational','both']
    test=['nested']*2+['branch']*4+['both']*4+['rational']*2+['nonlinear']*2+['branch','both']
    for role,fs in [('train',train),('test',test)]:
        for i,f in enumerate(fs):
            q,o=task(r,f'{role}-{i:02d}',role,f,role=='test' and i>=14)
            tasks.append(q);oracle.append(o)
    return tasks,oracle
if __name__=='__main__':
    out=Path(sys.argv[1]);seed=secrets.randbits(128);tasks,oracle=draw(seed)
    def put(name,x):(out/name).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
    def sha(name):return hashlib.sha256((out/name).read_bytes()).hexdigest()
    put('input.json',tasks);put('oracle.json',oracle);put('draw.json',dict(seed=seed,freeze=sha('freeze.json'),input=sha('input.json'),oracle=sha('oracle.json')))
