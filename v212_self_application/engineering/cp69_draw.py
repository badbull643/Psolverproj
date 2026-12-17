"""Developer-authored synthetic draw, fresh entropy after freeze.
All labels and witnesses are separate from solver input."""
import json,hashlib,random,secrets,sys
from pathlib import Path
from cp68_draw import t,c,X,lin,pair,rat,val,construct as old_construct
def construct(r,fam,w):
    if fam=='translation':
        # Random unit-slope and reflected-affine problems, not a supplied
        # program template. The roots are outside the initial probe range.
        a=r.randint(13,91);b=t('add',X,c(a)) if r.randrange(2) else t('sub',c(a),X)
        return b,rat(val(b,w))
    if fam=='reciprocal':
        # Reciprocal involutions, with variable target, exact rational data.
        k=r.randint(3,25);d=t('div',c(k*w),X)
        return d,c(k)
    if fam=='double-wrap':
        a,b=pair(r,w);d=lin(r);g=lin(r)
        return t('mul',t('div',a,d),g),t('mul',t('div',b,d),g)
    return old_construct(r,fam,w)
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
    tr=['same-den','factor','two-den','nested-ratio','factor','same-den','two-den','zero-product','hard-rational','double-wrap','reciprocal','translation']
    te=['same-den']*3+['factor']*3+['two-den']*3+['zero-product','nested-ratio','nonlinear','hard-rational','hard-rational','double-wrap','double-wrap','reciprocal','translation','same-den','factor']
    mt=['translation','reciprocal','translation','reciprocal']
    me=['translation','translation','reciprocal','reciprocal','translation','reciprocal','reciprocal']
    for role,fs,neg in [('train',tr,0),('test',te,2),('method_train',mt,0),('method_test',me,1)]:
        for i,f in enumerate(fs):
            q,o=task(r,f'{role}-{i:02d}',role,f,neg>0 and i>=len(fs)-neg);tasks.append(q);oracle.append(o)
    return tasks,oracle
if __name__=='__main__':
    p=Path(sys.argv[1]);seed=secrets.randbits(128);tasks,oracle=draw(seed)
    def put(n,x):(p/n).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
    def sha(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
    put('input.json',tasks);put('oracle.json',oracle);put('draw.json',dict(seed=seed,freeze=sha('freeze.json'),input=sha('input.json'),oracle=sha('oracle.json'),prior=sha('prior.json'),history=sha('history.json')))
