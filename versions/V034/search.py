import itertools as it, time,json,math,resource
from sympy import Matrix,ilcm
from scipy.optimize import linprog
from time import perf_counter as now
def load(f):return json.load(open(f+'.json'))
def put(f,d):json.dump(d,open(f+'.json','w'))
def timed(fn,*args):
    t=now();r=fn(*args);return r,now()-t
def elim(a,b,first=False):
    piv={};deps=[]
    for i,x in enumerate(a):
        y=b[i];h=1<<i
        while x:
            p=x.bit_length()
            if p not in piv:piv[p]=(x,y,h);break
            u,v,w=piv[p];x^=u;y^=v;h^=w
        if not x:
            if first and y:return h
            deps.append((h,y))
    return 0 if first else deps
def shrink(a,b):
    I=list(range(len(a)))
    for i in I[:]:
        J=[j for j in I if j!=i]
        if elim([a[j] for j in J],[b[j] for j in J],True):I=J
    return sum(1<<i for i in I) if elim(a,b,True) else 0
def binary(a,b):
    D=elim(a,b)
    if not any(y for h,y in D):return 0,0
    if len(D)>18:return None,0
    best=0;y=h=0
    for i in range(1,1<<len(D)):
        u,v=D[(i&-i).bit_length()-1];h^=u;y^=v
        if y and (not best or h.bit_count()<best.bit_count()):best=h
    return best,(1<<len(D))-1
def integer(v):
    d=math.lcm(*(int(x.q) for x in v))
    z=[int(x*d) for x in v]
    g=math.gcd(*z) or 1
    return [x//g for x in z]
def dot(u,v):return sum(x*y for x,y in zip(u,v))
def null(a):return [integer(x) for x in Matrix(a).T.nullspace()]
def lp(a,b):
    # A basic feasible dual point with b.y=-1
    r=linprog([1]*len(a),A_eq=list(zip(*a))+[b],b_eq=[0]*len(a[0])+[-1],method='highs')
    if r.status==2:return [],'infeasible dual'
    if not r.success:return None,str(r.message)
    I=[i for i,x in enumerate(r.x) if x>1e-8]
    D=null([a[i] for i in I])
    if len(D)!=1:return None,'support failed'
    y=D[0];y=[-x for x in y] if y[0]<0 else y
    if min(y)<0 or dot(y,[b[i] for i in I])>=0:return None,'sign failed'
    z=[0]*len(b)
    for i,x in zip(I,y):z[i]=x
    return z,'verified'
def det(a):
    if not a:return 1
    return sum((-1)**j*x*det([r[:j]+r[j+1:] for r in a[1:]]) for j,x in enumerate(a[0]) if x)
def circuits(a,b):
    D=null(a);d=len(D)
    if not d:return [],0,0
    rows=list(zip(*D));keys=set()
    for r in rows:
        g=math.gcd(*r)
        if g:
            if next(x for x in r if x)<0:g=-g
            keys.add(tuple(x//g for x in r))
    tries=math.comb(len(keys),d-1)
    if tries>30000:return None,tries,d
    best=[];s=len(a)+1
    for M in it.combinations(sorted(keys),d-1):
        v=[(-1)**i*det([r[:i]+r[i+1:] for r in M]) for i in range(d)]
        y=[dot(r,v) for r in rows]
        if max(y)<=0:y=[-x for x in y]
        if min(y)<0 or dot(y,b)>=0:continue
        k=sum(bool(x) for x in y)
        if k<s:
            g=math.gcd(*y);best=[x//g for x in y];s=k
    return best,tries,d
def graph(a,b):
    n=len(a[0]);edges=[(r.index(-1),r.index(1),w) for r,w in zip(a,b)]
    D=[[0 if i==j else math.inf for j in range(n)] for i in range(n)]
    for k in range(1,n+1):
        E=[[math.inf]*n for i in range(n)]
        for i,row in enumerate(D):
            for u,v,w in edges:
                z=row[u]+w
                if z<E[i][v]:E[i][v]=z
            if E[i][i]<0:return k
        D=E
    return 0
def mask(h,m):return [h>>i&1 for i in range(m)] if h else []
def compile_plan(a,b,y,p,width):
    def build(I):
        if len(I)==1:return I[0]
        k=min(width+1,len(I));parts=[I[j::k] for j in range(k)]
        tests=[]
        for J in parts[:-1]:
            if p:
                q=c=0
                for i in J:q^=a[i];c^=b[i]
            else:
                q=[sum(y[i]*a[i][j] for i in J) for j in range(len(a[0]))];c=sum(y[i]*b[i] for i in J)
            tests.append([q,c])
        return [tests,[build(J) for J in parts]]
    return build([i for i,x in enumerate(y) if x])
def main():
    t=now();bs=load('binary');rs=load('real');print('read',now()-t)
    out={};plans={}
    for s,(n,a,b) in bs.items():
        (h,k),dt=timed(binary,a,b)
        f,ft=timed(elim,a,b,True);g,gt=timed(shrink,a,b)
        out[s]=dict(exact=h,tries=k,first=f,delete=g,search=dt,first_t=ft,delete_t=gt)
        if h or f:plans[s]=[a,b,mask(h or f,len(b)),True]
    for s,(a,b) in rs.items():
        (y,k,d),dt=timed(circuits,a,b)
        (l,status),lt=timed(lp,a,b)
        r=out[s]=dict(exact=y,tries=k,nullity=d,lp=l,status=status,search=dt,lp_t=lt)
        if not s.endswith('mix'):r['graph'],r['graph_t']=timed(graph,a,b)
        if y or l:plans[s]=[a,b,y or l,False]
    put('results',out);trees={};st=now()
    for s,(a,b,y,p) in plans.items():
        trees[s]={w:compile_plan(a,b,y,p,w) for w in (1,3,len(a))}
    print('compile',now()-st);put('plans',trees)
    for group in (bs,rs):
        print(len(group),[(k,round(sum(out[s].get(k,0) for s in group),6)) for k in ['search','first_t','delete_t','lp_t','graph_t','tries']])
    print('wall RSS',now()-t,resource.getrusage(0).ru_maxrss)
if __name__=='__main__':main()
