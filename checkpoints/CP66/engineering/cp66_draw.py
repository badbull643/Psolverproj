"""Synthetic, developer-authored grammar; an independent exact evaluator.
No oracle values enter the candidate input. The random seed is drawn after freeze.
"""
import random,secrets,json,operator,hashlib,sys
from fractions import Fraction
from pathlib import Path
OPS={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'div':operator.truediv}
HEADS=tuple(OPS)
def term(op,*args):return ['term',op,list(args)]
def c(x):return term('const',['int',x])
x=term('var',['str','x'])
def val(t,w):
    op=t[1];args=t[2]
    if op=='const':return Fraction(args[0][1])
    if op=='var':return Fraction(w)
    if op=='eq':return val(args[0],w)==val(args[1],w)
    return OPS[op](val(args[0],w),val(args[1],w))
def rat(v):return c(v.numerator) if v.denominator==1 else term('div',c(v.numerator),c(v.denominator))
def walk(r,s,n,w):
    for _ in range(n):
        while True:
            h=r.choice(HEADS);k=r.randint(2,19);v=c(k);a,b=(s,v) if r.randrange(2)==0 else (v,s)
            z=term(h,a,b)
            try:out=val(z,w)
            except ZeroDivisionError:continue
            if out.numerator.bit_length()>80 or out.denominator.bit_length()>80:continue
            s=z;break
    return s
def task(r,label,depth,role,branch=False,negative=False):
    w=r.randint(21,170)
    while True:
        a=walk(r,x,depth,w)
        if branch:
            b=walk(r,x,r.randint(1,3),w);a=term(r.choice(('add','sub','mul')),a,b)
        try:target=val(a,w)
        except ZeroDivisionError:continue
        if abs(target)<1 or target.numerator.bit_length()>80:continue
        break
    right=rat(target)
    if negative:
        # Literal bounds disjoint from the generated witness, and independently
        # enumerate to see whether another witness exists. No result used by solver.
        lo,hi=-30,10
    else:lo,hi=-200,200
    body=term('eq',a,right) if r.randrange(2)==0 else term('eq',right,a)
    answers=[]
    for j in range(lo,hi+1):
        try:
            if val(body,j):answers.append(j)
        except ZeroDivisionError:pass
    if negative and answers:return task(r,label,depth,role,branch,negative)
    claim=term('exists',x,term('dom_integers',c(lo),c(hi)),body)
    return dict(id=label,role=role,mission=dict(schema='psolver-v185',kind='evaluate',parameters={},term=claim)),dict(id=label,truth=bool(answers),witnesses=answers,depth=depth,branch=branch,negative=negative)
def draw(seed):
    r=random.Random(seed);ts=[];oracle=[]
    # Training varied depths; no supplied algorithms or learned definitions.
    for i,d in enumerate([1]*8+[2,2,3,3,4,4,5,5]):
        a,b=task(r,f'train-{i:02d}',d,'train');ts.append(a);oracle.append(b)
    for i,d in enumerate([3,4,5,6,8,10,12,16,2,3,4,6]):
        a,b=task(r,f'test-{i:02d}',d,'test',branch=i in (8,9),negative=i>=10);ts.append(a);oracle.append(b)
    return ts,oracle
if __name__=='__main__':
    out=Path(sys.argv[1]);seed=secrets.randbits(128)
    tasks,oracle=draw(seed)
    def put(p,data):p.write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
    put(out/'input.json',tasks);put(out/'oracle.json',oracle)
    put(out/'draw.json',dict(seed=seed,source_manifest=hashlib.sha256((out/'freeze.json').read_bytes()).hexdigest(),input=hashlib.sha256((out/'input.json').read_bytes()).hexdigest(),oracle=hashlib.sha256((out/'oracle.json').read_bytes()).hexdigest()))
