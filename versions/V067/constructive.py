"""Exploratory constructive proof. Integer arithmetic and direct dense check."""
import json,time,math
from collections import Counter
from pathlib import Path
def construct(J):
    k,m=len(J),max(J)
    F=[sum(j>i for j in J) for i in range(m)]
    P=[1];D=1;H=[0]
    touched=0
    for t in range(1,2*m-1):
        # At step t, H records (D-P)/F with P=(k+sum z^j)^t.
        H=[2*k*h for h in H]+[0]*max(0,len(P)+1-len(H))
        Q=[0]*(len(P)+m)
        for i,b in enumerate(P):
            H[i]+=b;H[i+1]-=b
            Q[i]+=k*b
            for j in J:Q[i+j]+=b
            touched+=len(J)+3
        P=Q;D*=2*k
        for a in range(len(P)-m+1):
            if all(P[a+i]>0 for i in range(m)):
                # Scale by k so every positive coefficient can pay for F.
                H=[k*h for h in H]+[0]*max(0,a+1-len(H));H[a]+=1
                return H,k*D,t,touched
    raise AssertionError(J)
def verify(J,H,D):
    F=[sum(j>i for j in J) for i in range(max(J))]
    R=[D]+[0]*(len(H)+len(F)-2)
    for i,h in enumerate(H):
        for j,f in enumerate(F):R[i+j]-=h*f
    assert min(R)>=0 and sum(R)==D-sum(J)<D
    return len(H)*len(F)
def main():
    out=[];s=v=0
    for mask in range(1,1024):
        if mask.bit_count()<2:continue
        J=[j+1 for j in range(10) if mask>>j&1]
        start=time.perf_counter_ns()
        g=math.gcd(*J);L=[j//g for j in J]
        H,D,t,touch=construct(L)
        mid=time.perf_counter_ns()
        checks=verify(L,H,D)
        end=time.perf_counter_ns()
        s+=mid-start;v+=end-mid
        out.append(dict(mask=mask,D=D,H=H,steps=t,checks=checks,touch=touch))
    Path('constructive.json').write_text(json.dumps(out,sort_keys=True)+'\n')
    print('total',len(out),'max averaging rounds',max(q['steps'] for q in out),'max D bits',max(q['D'].bit_length() for q in out),'total check products',sum(q['checks'] for q in out),'max H length',max(len(q['H']) for q in out))
    print('build ns',s,'verify ns',v)
if __name__=='__main__':main()
