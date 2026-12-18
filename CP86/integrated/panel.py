"""External problem constructors and independent finite evaluator."""
from itertools import product
import sys
from engine import ROOT, goal
sys.path.insert(0,str(ROOT/'CP85'))
from cp85_worlds import TRAIN,EXAM
from cp85_fresh import FRESH


def datasets():
    fit,dev,test=[],[],[]
    for part,src in [(fit,TRAIN),(dev,EXAM),(test,FRESH)]:
        for _,name,f in src:
            seq=[f(i) for i in range(41)]
            xs=[(i,*reversed(seq[i-3:i])) for i in range(3,12)]
            part.append(('sequence',name,xs,seq[3:12],seq))
    def add(part,kind,name,domain,fn):
        xs=[x for i,x in enumerate(domain) if i%3!=1]
        ys=[fn(*x) for x in xs]
        part.append((kind,name,xs,ys,[(x,fn(*x)) for x in domain]))
    numbers=list(product(range(-3,4),repeat=2))
    bits=list(product(range(2),repeat=4))
    edges=list(product(range(2),repeat=6))
    for part,exprs in [
        (fit,[lambda x,y:x*x+y,lambda x,y:(x+y)**2,lambda x,y:x*(x-1),
              lambda x,y:x*y+x,lambda x,y:x*x-y*y,lambda x,y:(x-y)**2]),
        (dev,[lambda x,y:y*(y-1),lambda x,y:x*x+2*y,lambda x,y:(x+y)*(x-1)]),
        (test,[lambda x,y:(x+1)*(y-1),lambda x,y:x*x+y*y,lambda x,y:x*x-y,
               lambda x,y:x*y-y,lambda x,y:(x-y)**3,lambda x,y:(x+y)*(x+y-1),
               lambda x,y:x*x+y*y-2*x*y+x,lambda x,y:(x+1)**2+y])]:
        for i,f in enumerate(exprs):
            add(part,'arithmetic','pair'+str(i),numbers,f)
    for part,exprs in [
        (fit,[lambda a,b,c,d:1-a*b,lambda a,b,c,d:int(a!=b),
              lambda a,b,c,d:int(a+b+c>=2),lambda a,b,c,d:a*b+c-a*b*c]),
        (dev,[lambda a,b,c,d:1-b*c,lambda a,b,c,d:int(a+b==1 or c==1)]),
        (test,[lambda a,b,c,d:int(b!=d),lambda a,b,c,d:int(a+b+c+d>=2),
               lambda a,b,c,d:int(a+b<c+d),lambda a,b,c,d:a*b+(1-a)*c,
               lambda a,b,c,d:1-a*b*c,lambda a,b,c,d:int(a*b==c*d)])]:
        for i,f in enumerate(exprs):
            add(part,'logic','predicate'+str(i),bits,f)
    # Edges of K4 in lexicographic order. Only raw incidence bits enter search.
    for part,exprs in [
        (fit,[('degree0',lambda a,b,c,d,e,f:a+b+c),
              ('triangle012',lambda a,b,c,d,e,f:a*b*d)]),
        (dev,[('degree1',lambda a,b,c,d,e,f:a+d+e)]),
        (test,[('degree3',lambda a,b,c,d,e,f:c+e+f),
               ('triangle123',lambda a,b,c,d,e,f:d*e*f),
               ('two-step 0 to 3',lambda a,b,c,d,e,f:a*e+b*f),
               ('degree comparison',lambda a,b,c,d,e,f:int(a+b+c<d+e+a)),
               ('edge count',lambda a,b,c,d,e,f:a+b+c+d+e+f),
               ('opposite edge pairs',lambda a,b,c,d,e,f:a*f+b*e+c*d)])]:
        for name,f in exprs:
            add(part,'graph',name,edges,f)
    # A predicate describing feasible assignments is requested on a finite grid.
    for part,exprs in [
        (fit,[lambda x,y:int(x+y<1),lambda x,y:int(x*y<0)]),
        (dev,[lambda x,y:int(x*x<y)]),
        (test,[lambda x,y:int(x+y<0),lambda x,y:int(x*y<=1),
               lambda x,y:int(x*x+y*y<3),lambda x,y:int(x-y<2),
               lambda x,y:int(x*x==y),lambda x,y:int(0<x+y<3)])]:
        for i,f in enumerate(exprs):
            add(part,'constraint','feasible'+str(i),numbers,f)
    return fit,dev,test


def task(a,row):
    return goal(a,row[2],row[3])


def scalar(p,x):
    # Separate, bottom-up interpreter. No calls to engine.run or engine.apply.
    todo=[(p,False)]
    stack=[]
    while todo:
        t,ready=todo.pop()
        if t.kind=='atom' and type(t.atom) is int and t.atom in (0,1):
            v=t.atom
        elif t.op=='arg':
            j,=t.args
            if type(j.atom) is not int or not 0<=j.atom<len(x):
                raise ValueError('bad column')
            v=x[j.atom]
        elif not ready:
            left,right=t.args
            todo.extend([(t,True),(right,False),(left,False)])
            continue
        else:
            b,a=stack.pop(),stack.pop()
            if t.op=='add': v=a+b
            elif t.op=='sub': v=a-b
            elif t.op=='mul': v=a*b
            elif t.op=='lt': v=int(a<b)
            else: raise ValueError('bad opcode')
        if abs(v)>=2**128:
            raise OverflowError
        stack.append(v)
    if len(stack)!=1:
        raise ValueError('bad stack')
    return stack[0]


def status(p,row):
    if p is None:
        return 'miss'
    kind,_,xs,ys,target=row
    if [scalar(p,x) for x in xs]!=ys:
        raise ValueError('invalid training prediction')
    try:
        if kind=='sequence':
            out=target[:3]
            for i in range(3,41):
                out.append(scalar(p,(i,*reversed(out[-3:]))))
            return 'ok' if out==target else 'wrong'
        return 'ok' if all(scalar(p,x)==y for x,y in target) else 'wrong'
    except OverflowError:
        return 'overflow'
