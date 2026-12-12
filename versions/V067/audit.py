"""Outside audit of the two V67 datasets. Also remove the vacuous test at 1."""
import json,csv,sys
from collections import Counter
from math import isqrt,gcd,prod
from itertools import product
from pathlib import Path
from time import perf_counter_ns as clock
def read(name):return json.loads(Path(name+'.json').read_text())
def factors(n):
    return sorted({y for x in range(1,isqrt(n)+1) if n%x==0 for y in (x,n//x)})
def check():
    groups={name:Counter() for name in ['eligible','other','original','odd_extension']}
    last=0
    with open('divisors.csv') as f:
        rows=csv.DictReader(f)
        for n in range(4,5001):
            d=factors(n)
            if len(d)<3:continue
            p=d[1]
            q=next((x for x in d[2:] if x%p),None)
            if q:h=d.index(q)-1
            for a,b in product(range(-3,4),repeat=2):
                row=next(rows)
                assert (n,a,b)==tuple(int(row[i]) for i in ['n','a','b'])
                assert bool(int(row['eligible']))==(a%p!=0)
                assert bool(int(row['prime_power']))==(q is None)
                bad=[i for i in range(1,len(d)-2) if (a*d[i+1]+b*d[i+2])%d[i]]
                assert int(row['passes'])==int(not bad)
                assert int(row['first_bad_index'])==(bad[0] if bad else -1)
                assert int(row['last_bad_index'])==(bad[-1] if bad else -1)
                up=bad[0] if bad else len(d)-3
                down=len(d)-2-bad[-1] if bad else len(d)-3
                assert up==int(row['forward'])-1 and down==int(row['reverse'])-int(not bad)
                if q and a%p:
                    assert down==h and down-up<=1
                tags=['eligible' if a%p else 'other']
                if (a,b)==(1,1):tags+=['original']
                if (a,b)==(2,-3) and n%2:tags+=['odd_extension']
                for group in tags:
                    groups[group].update(rows=1,passed=int(not bad),forward=up,reverse=down,forward_wins=int(up<down),reverse_wins=int(up>down),ties=int(up==down))
        assert next(rows,None) is None
    return groups
def check_polys():
    # Verify H times the original divided-offset difference, without using search or F.
    records=read('certificates')
    seen=set();count=0
    for r in records:
        J,g,H,D=r['J'],r['g'],r['H'],r['D']
        assert g==gcd(*J) and D>0 and r['reduced']==[j//g for j in J]
        key=sum(1<<(j-1) for j in J)
        assert key not in seen;seen.add(key)
        c=Counter()
        for i,h in enumerate(H):
            for j in J:
                c[i+j//g]+=h;c[i]-=h;count+=2
        c[0]+=D;c[1]-=D
        t=norm=0
        for j in range(max(c)+1):
            t+=c[j];norm+=abs(t)
        assert t==0 and norm==r['norm']<D
    assert seen=={m for m in range(1024) if m.bit_count()>=2}
    return dict(certificates=len(seen),accumulations=count)
if __name__=='__main__':
    start=clock()
    out=dict(skip_one=check(),independent=check_polys())
    Path('audit.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
    print(json.dumps(out,indent=1),'audit seconds',(clock()-start)/1e9)
