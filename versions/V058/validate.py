"""Independent projections and replay. No use of mine.close or the policy scorer."""
from core import *
from itertools import combinations
from collections import Counter
import csv
def direct(name,q,L):
    t=now();D=q['D'];F=q['F'][:q['sizes'][0]];kmax=4 if name=='arithmetic' else 3
    # Directly project the base functions on each tuple. Also check each repair via
    # semantic characterisations or complete truth-table enumeration.
    if name=='arithmetic':
        assert len(set(q['F']))==2048
        for f,(a,c,b) in zip(q['F'],q['expr']):
            indices=[(u,v) for v in range(4) for u in range(v)]
            for j,x in enumerate(D):
                v=c+sum(x>>i&1 for i in bits(a))+sum((x>>indices[i][0])&(x>>indices[i][1])&1 for i in bits(b))
                assert v%2==f>>j&1
    bad=set();allbad=set()
    for k in range(1,kmax+1):
        for S in combinations(range(len(D)),k):
            M=sum(1<<j for j in S)
            observed={f&M for f in F}
            a=M
            while True:
                if a not in observed:
                    allbad.add((M,a))
                    if all((M^(1<<i),a&~(1<<i)) not in allbad for i in S):bad.add((M,a))
                if not a:break
                a=(a-1)&M
    assert bad==set(map(tuple,L[0]))
    check1=set();check2=set()
    if name!='arithmetic':
        check2.add((1<<(len(D)-1),0))
        for i,a in enumerate(D):
            for j,b in enumerate(D[:-1]):
                if i!=j and a&b==a:check2.add((1<<i|1<<j,1<<i))
        for i,j in combinations(range(len(D)),2):
            a,b=D[i],D[j]
            for k,x in enumerate(D):
                if k not in (i,j) and (a&b)&x==a&b and x|(a|b)==a|b:
                    check1.add((1<<i|1<<j|1<<k,1<<i|1<<j))
    else:
        for i,j,k,l in combinations(D,4):
            if i^j^k^l:continue
            m=(1<<i|1<<j|1<<k|1<<l)
            for s in [1<<i,1<<j,1<<k,1<<l]:
                check1.add((m,s));check1.add((m,m^s))
        check2.add((1,1))
    assert check1==set(map(tuple,L[1])) and check2==set(map(tuple,L[2]))
    print(name,len(bad),len(check1),len(check2),'verified',flush=True)
    return now()-t
def main():
    times={}
    for name in ['sets','linear','arithmetic']:
        q=load(name+'.json');L=load(name+'_laws.json')
        times[name]=direct(name,q,L)
        F=q['F'];K=q['group']
        start=now()
        with open('results.csv') as file:rows=[r for r in csv.DictReader(file) if r['domain']==name]
        forbidden=set((m,y) for m,y in L[0] if m.bit_count()<=3)
        for arm in sorted({r['arm'] for r in rows}):
            T=load(name+'_'+('law' if arm=='hand' else arm)+'.json')['tree'];tot=[Counter() for _ in range(4)]
            @lru_cache(None)
            def hit(X,y):
                D=list(bits(X))
                for b in (1,2,3):
                    for I in combinations(D,b):
                        v=sum(1<<u for u in I)
                        if (v,y&v) in forbidden:return True
                return False
            for h,f in enumerate(F):
                j=0;d=0;B=0;r=tot[K[h]]
                while j>=0:
                    x,y,n=T[j]
                    assert not B>>x&1;B|=1<<x;d+=1
                    j=y if f>>x&1 else n
                    if d==8 or j<0 and d<8:r['small']+=hit(B,B&f)
                assert j==-1-h;r['spent']+=d
            for g in range(4):
                for k,b in [('small','8'),('spent','0')]:
                    r,=[r for r in rows if r['arm']==arm and r['group']==str(g) and r['budget']==b]
                    assert tot[g][k]==round(float(r[k])*int(r['n']))
        print(name,'replay',len(F)*len(set(r['arm'] for r in rows)),flush=True)
        times[name+'replay']=now()-start
    save('validate_ns.json',times)
if __name__=='__main__':main()
