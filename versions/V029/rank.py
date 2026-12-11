from fractions import Fraction
import itertools, json, time
import numpy as np
from scipy.optimize import linprog
from run import pairs

def system(n,active,signs):
    size=n+len(active)*(2*n+1)
    rows=[]
    for j,((a,c,b,d),sign) in enumerate(zip(active,signs)):
        t=n+j*(2*n+1)
        rows.append(({t:-1},-1))
        bound={t:c-d}
        for i,x in enumerate(a+b):
            u=t+1+i
            bound[u]=1
            for h in [-1,1]:
                rows.append(({t:h*x,i%n:-h*sign,u:-1},0))
        rows.append((bound,0))
    return rows,size

def certify(rows,n):
    A=np.zeros((len(rows),n))
    b=np.array([rhs for row,rhs in rows])
    for i,(row,rhs) in enumerate(rows):
        for k,v in row.items():
            A[i,k]=v
    result=linprog(np.zeros(n),A,b,bounds=(None,None))
    if result.success:
        x=[Fraction(float(z)).limit_denominator(1000000) for z in result.x]
        if all(sum(x[k]*v for k,v in row.items())<=rhs for row,rhs in rows):
            return 'yes',list(map(str,x))
    else:
        dual=linprog(np.zeros(len(rows)),A_eq=np.vstack([A.T,b]),b_eq=[0]*n+[-1])
        if dual.success:
            y=[Fraction(float(z)).limit_denominator(1000000) for z in dual.x]
            total=[0]*n
            for w,(row,rhs) in zip(y,rows):
                for k,v in row.items():
                    total[k]+=w*v
            if min(y)>=0 and not any(total) and sum(w*rhs for w,(_,rhs) in zip(y,rows))<0:
                return 'no',list(map(str,y))
    return 'unknown',[]

def solve(n,outputs):
    P=pairs(outputs)
    if any(sum(abs(x-y) for x,y in zip(a,b))>d-c for a,c,b,d in P):
        return 'impossible',[]
    active=[r for r in P if sum(map(abs,r[0]+r[2]))>r[3]-r[1]]
    if not active:
        return 'zero',[]
    log=[]
    for tail in itertools.product([1,-1],repeat=len(active)-1):
        signs=(1,)+tail
        status,proof=certify(*system(n,active,signs))
        log.append([signs,status,proof])
        if status=='yes':
            return 'one',log
    return ('multiple' if all(x[1]=='no' for x in log) else 'unknown'),log

if __name__=='__main__':
    records={}
    for name,n,outputs in json.load(open('inputs.json')):
        start=time.perf_counter()
        result,log=solve(n,outputs)
        records[name]=[result,log,time.perf_counter()-start]
        print(name,result,len(log),flush=True)
    json.dump(records,open('rank.json','w'))
