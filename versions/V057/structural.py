"""Promise study. No list of target functions inside any learner."""
from core import *
from collections import Counter
def setup(D):
    low=[sum(1<<j for j,y in enumerate(D) if sub(y,x)) for x in D]
    high=[sum(1<<j for j,y in enumerate(D) if sub(x,y)) for x in D]
    coats=[i for i,x in enumerate(high) if x.bit_count()==2]
    return low,high,coats
def classify(D,coats,ask,linear):
    # Nonempty upward-closed target promised.
    p=D[-1];hits=0;skip=None
    for j in coats:
        if skip==j:continue
        if ask(j):
            p&=D[j];hits+=1
            if hits==2 and linear:
                # A third coatom implied by intersection of the first two.
                w=[v for v in coats if sub(p,D[v]) and v!=j and v not in first]
                assert len(w)==1
                if w[0]<j:return None
                skip=w[0]
            if hits==1:first=[j]
        elif sub(p,D[j]):return None
    for j in coats:
        if j!=skip and sub(p,D[j]) and not ask(j):return None
    if hits==0 or hits==1 or ask(D.index(p)):return p
    return None
def learn(D,low,high,ask,start):
    # Assuming upward closure, use monotonic inference and extract a fresh minimum positive.
    U=(1<<len(D))-1;yes=no=0;mins=[]
    def label(i):
        nonlocal yes,no
        if yes>>i&1:return True
        if no>>i&1:return False
        if ask(i):yes|=high[i];return True
        no|=low[i];return False
    if start:
        for i in range(len(D)-1,-1,-1):
            if high[i].bit_count()==2:label(i)
    covered=0
    while covered|no!=U:
        fresh=U&~(covered|no)
        # First re-use a known uncovered positive, else ask a maximal unclassified input.
        i=next(bits(yes&fresh)) if yes&fresh else fresh.bit_length()-1
        if not label(i):continue
        while True:
            below=low[i]&~(1<<i|no)
            if not below:break
            v=below.bit_length()-1
            if label(v):i=v
        mins.append(i);covered|=high[i]
    return covered,sorted(mins)
def exhaustive(D,low,high):
    # Generate every upward closure by branching on one still-undecided point.
    def gen(y,n):
        v=((1<<len(D))-1)&~(y|n)
        if not v:
            if y:yield y
            return
        i=next(bits(v))
        yield from gen(y|high[i],n)
        yield from gen(y,n|low[i])
    yield from gen(0,0)
def run():
    rows={}
    for name in ['sets','linear']:
        D,n=inputs(name);low,high,C=setup(D)
        if name=='sets':
            # Six-element monotone universe is large. Census through four elements for verification.
            small=sorted(range(16),key=lambda v:(v.bit_count(),v))
        else:small=[v for v in D if v<128]
        for test,E in [('small',small),('full',D)]:
            L,H,coat=setup(E);Cat=set(H);log=[]
            if test=='small':tasks=list(exhaustive(E,L,H))
            else:
                tasks=sorted(set(H)|{a|b for i,a in enumerate(H) for b in H[:i]}|
                        {h for tag,h in external(name) if 'rank_at_least' in tag})
            for h in tasks:
                costs=[];traces=[]
                for method in [0,1,2]:
                    cache={}
                    def ask(j):
                        if j not in cache:cache[j]=bool(h>>j&1)
                        return cache[j]
                    if method==0:
                        z=classify(E,coat,ask,name=='linear')
                        assert (z is None)==(h not in Cat)
                        if z is not None:assert H[E.index(z)]==h
                        assert len(cache)<=len(coat)+(name=='sets')
                    else:
                        ans,g=learn(E,L,H,ask,method==2)
                        assert ans==h
                        assert g==[i for i in bits(h) if L[i]&h==1<<i]
                    costs.append(len(cache));traces.append(list(cache))
                log.append(dict(target=h,terms=len(g),cost=costs,asked=traces))
            rows[name+test]=log
            print(name,test,len(log),'coats',len(coat))
            for a in [1,2,3]:
                v=[t['cost'] for t in log if min(3,t['terms'])==a]
                if v:print('terms',a,len(v),[(round(sum(c)/len(c),4),max(c)) for c in zip(*v)])
    save('structural.json',rows)
if __name__=='__main__':
    t=now();run();save('structural_ns.json',now()-t)
