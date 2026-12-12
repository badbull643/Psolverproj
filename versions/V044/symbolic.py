from batch import *
import time,resource,json
from functools import cache
# States (all flags still compatible with U, first-hit A possible, zero possible)
# Compute exact attainable labels via per-position automaton, without generator.
def check(n,p):
 vals=[-1]*(6*n);count=[0,0,0]
 def side(h):
    st={(True,None)}
    for j in range(h,2*n,2):
        a,b,c=vals[3*j:3*j+3]
        st={(u and y==1,(y==0 and z==1) if v is None and x else v)
          for u,v in st for x in (0,1) if x==a or a<0
          for y in (0,1) if y==b or b<0 for z in (0,1) if z==c or c<0}
    return {1 if u else 2 if v else 0 for u,v in st}
 def walk(t,c,h,k):
    leaf=isinstance(t,int)
    if leaf or (h and t[0]//3%2):
        R={tuple(i+j==3 for j in sorted(side(1))) for i in side(0)}
        if leaf:
            assert all(v==t for r in R for v in r)
            count[0]+=1;count[1]=max(c,count[1]);count[2]=max(k,count[2]);return
        k+=len(R)>1
    i,l,r=t;assert vals[i]<0
    for a,u in enumerate((l,r)):
        vals[i]=a;walk(u,c+(1,3,2*n-i//3)[i%3],i//3%2==0,k)
    vals[i]=-1
 walk(p,0,False,0)
 return count
def relax(n,s):
 # Allow stopping as soon as either side has n combined selectors and flags.
 # For each (e,o), flags cannot help reach any other selector state, so
 # postpone them until the terminal run. Cross-check with full DP below.
 @cache
 def rec(e,o,h):
    d=e-o
    if d < -s or d>s+1:return 999
    if e+(s+d)//2>=n-1:return 0
    if o+(s+1-d)//2>=n-1:return int(h)
    return min(rec(e+1,o,True),int(h)+rec(e,o+1,False))
 return rec(0,0,False)
def allstates(n,s):
 @cache
 def rec(e,o,a,b,h):
    if max(e+a,o+b)>=n:return 0
    if o-e+2*a>s or e-o-1+2*b>s:return 999
    return min(rec(e+1,o,a,b,1),rec(e,o,a+1,b,1),h+rec(e,o+1,a,b,0),h+rec(e,o,a,b+1,0))
 return rec(0,0,0,0,0)
if __name__=='__main__':
 t=time.perf_counter();H=[]
 for n in range(2,31):
    for s in range(n):
        q=exits(n,s)
        assert relax(n,s)==q
        if n<=15:assert allstates(n,s)==q
    for k in sorted({exits(n,s) for s in range(n)}):
        z=check(n,plan(n,k))
        assert z[1:]==[5*n+4+extra(n,k),k],(n,k,z)
        H.append([n,k,*z])
    if n%5==0:print(n,len(H),time.perf_counter()-t,flush=True)
 json.dump(H,open('symbolic.json','w'));print(len(H),sum(x[2] for x in H),time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
