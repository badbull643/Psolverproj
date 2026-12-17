"""Developer-authored synthetic graph families, hidden coordinate used only by generator.
Literal input contains source equations, no witness labels or structural annotations.
"""
import json,hashlib,random,secrets,sys,operator
from fractions import Fraction as F
from pathlib import Path
OPS={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'div':operator.truediv}
def t(op,*xs):return ['term',op,list(xs)]
def c(x):return t('const',['int',x])
X=t('var',['str','x'])
def val(z,w):
    op=z[1];a=z[2]
    if op=='const':return F(a[0][1])
    if op=='var':return F(w)
    if op=='eq':return val(a[0],w)==val(a[1],w)
    return OPS[op](val(a[0],w),val(a[1],w))
def rat(x):return c(x.numerator) if x.denominator==1 else t('div',c(x.numerator),c(x.denominator))
def lin(r):
    a=r.randint(4,31);b=r.randint(13,83)
    z=t('mul',c(a),X) if r.randrange(2) else t('mul',X,c(a))
    return t('add',z,c(b)) if r.randrange(2) else t('add',c(b),z)
def branch(r):
    a,b=lin(r),lin(r)
    return t(r.choice(('add','sub')),a,b)
def pair(r,w):
    a=branch(r) if r.randrange(2) else lin(r);b=branch(r) if r.randrange(2) else lin(r)
    gap=val(a,w)-val(b,w)
    return a,t('add',b,rat(gap)) if r.randrange(2) else t('add',rat(gap),b)
def construct(r,fam,w):
    if fam=='same-den':
        a,b=pair(r,w);d=lin(r);return t('div',a,d),t('div',b,d)
    if fam=='factor':
        a,b=pair(r,w);g=lin(r)
        return t('mul',*( (g,a) if r.randrange(2) else (a,g) )),t('mul',*( (g,b) if r.randrange(2) else (b,g) ))
    if fam=='two-den':
        d,e=lin(r),lin(r);a=c(r.randint(7,43));b=rat(val(a,w)*val(e,w)/val(d,w))
        return t('div',a,d),t('div',b,e)
    if fam=='nested-ratio':
        a=t('add',t('div',branch(r),lin(r)),c(r.randint(2,19)))
        return a,rat(val(a,w))
    if fam=='zero-product':
        a=lin(r);b=lin(r);b=t('sub',b,rat(val(b,w)));return t('mul',a,b),c(0)
    if fam=='affine':return pair(r,w)
    if fam=='nonlinear':
        a=t('mul',branch(r),lin(r));return a,rat(val(a,w))
    if fam=='hard-rational':
        a=t(r.choice(('add','sub')),t('div',branch(r),lin(r)),t('div',lin(r),lin(r)))
        return a,rat(val(a,w))
    raise ValueError(fam)
def task(r,id,role,fam,negative=False):
    while True:
        w=r.randint(53,175)
        try:a,b=construct(r,fam,w)
        except ZeroDivisionError:continue
        if r.randrange(2):a,b=b,a
        body=t('eq',a,b);lo,hi=(-30,10) if negative else (0,200);ws=[]
        for x in range(lo,hi+1):
            try:
                if val(body,x):ws.append(x)
            except ZeroDivisionError:pass
        if negative and ws or not negative and (w not in ws or len(ws)>4):continue
        claim=t('exists',X,t('dom_integers',c(lo),c(hi)),body)
        return dict(id=id,role=role,mission=dict(schema='psolver-v185',kind='evaluate',parameters={},term=claim)),dict(id=id,family=fam,truth=bool(ws),witnesses=ws,negative=negative)
def draw(seed):
    r=random.Random(seed);tasks=[];oracle=[]
    train=['same-den','factor','two-den','nested-ratio','factor','same-den','two-den','zero-product','affine','nonlinear','hard-rational','affine']
    test=['same-den']*3+['factor']*3+['two-den']*2+['zero-product']*2+['nested-ratio','nonlinear','hard-rational','hard-rational','same-den','factor']
    for role,fs in [('train',train),('test',test)]:
        for i,f in enumerate(fs):
            q,o=task(r,f'{role}-{i:02d}',role,f,role=='test' and i>=14);tasks.append(q);oracle.append(o)
    return tasks,oracle
if __name__=='__main__':
    p=Path(sys.argv[1]);seed=secrets.randbits(128);tasks,oracle=draw(seed)
    def put(n,x):(p/n).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
    def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
    put('input.json',tasks);put('oracle.json',oracle);put('draw.json',dict(seed=seed,freeze=sha('freeze.json'),input=sha('input.json'),oracle=sha('oracle.json'),prior=sha('prior.json')))
