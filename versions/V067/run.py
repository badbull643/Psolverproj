"""V67 deterministic diagnostics. Standard library only."""
from itertools import product
from time import perf_counter_ns as clock
from math import gcd
from collections import Counter
from pathlib import Path
import json,csv,sys,platform,hashlib
if not __debug__:raise RuntimeError('enable assertions')
timings=Counter()
def timed(key,fn,*args):
    start=clock()
    v=fn(*args)
    timings[key]+=clock()-start
    return v
def table(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def write(name,x):
    Path(name+'.json').write_text(json.dumps(x,sort_keys=True,indent=1)+'\n')
def sieve(limit):
    d=[[] for i in range(limit+1)]
    for i in range(1,limit+1):
        for m in range(i,limit+1,i):d[m].append(i)
    return d
def scan(d,a,b,reverse):
    order=range(len(d)-3,-1,-1) if reverse else range(len(d)-2)
    for j,i in enumerate(order,1):
        if (a*d[i+1]+b*d[i+2])%d[i]:return False,j,i
    return True,j,-1
def strip(n,p):
    probes=divisions=0
    while n>1:
        probes+=1
        if n%p:break
        n//=p;divisions+=1
    return n==1,probes,divisions
def unique(n):
    f=2;primes=set();probes=0
    while f*f<=n:
        probes+=1
        if n%f:f+=1
        else:primes.add(f);n//=f
    if n>1:primes.add(n)
    return len(primes)==1,probes
def divisors():
    D=timed('sieve',sieve,5000)
    sums={};rows=[];C=Counter(appends=sum(map(len,D)))
    for n,d in enumerate(D):
        if len(d)<3:continue
        p=d[1];power,m,w=timed('strip',strip,n,p)
        independent,tests=timed('trial_check',unique,n)
        assert independent==power
        C.update(composites=1,powers=int(power),strip_mod=m,strip_div=w,audit_mod=tests)
        for a,b in product(range(-3,4),repeat=2):
            good=bool(a%p)
            key='eligible' if good else 'other'
            c=sums.setdefault(key,Counter())
            forward,j,l=timed('forward',scan,d,a,b,False)
            reverse,k,r=timed('reverse',scan,d,a,b,True)
            assert forward==reverse and (not good or forward==power)
            if a==2 and b==-3 and n%2:assert forward==power
            c.update(cases=1,passed=int(forward),mixed_pass=int(forward and not power),forward=j,reverse=k,reverse_faster=int(k<j),forward_faster=int(j<k),ties=int(k==j))
            rows.append([n,a,b,int(good),int(power),int(forward),j,k,l,r])
    with open('divisors.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('n a b eligible prime_power passes forward reverse first_bad_index last_bad_index'.split());w.writerows(rows)
    return dict(base=C,**sums)
def poly(J):
    F=[];left=len(J);S=set(J)
    for i in range(max(J)):
        left-=int(i in S);F.append(left)
    return F
def search(J):
    F=poly(J);k=F[0];D=1;R=[1]+[0]*(len(F)-1);digits=[]
    for m in range(1,257):
        t=R[0];digits.append(t);D*=k
        R=[k*R[i]-t*F[i] for i in range(1,len(F))]+[0]
        if sum(map(abs,R))<D:
            H=[];scale=1
            for v in reversed(digits):
                H.append(v*scale);scale*=k
            return m,D,H[::-1]
    return m,D,[]
def verify(J,D,H):
    assert D>0 and H
    F=[sum(j>i for j in J) for i in range(max(J))]
    T=[0]*(len(H)+len(F)-1)
    for i,x in enumerate(F):
        for j,y in enumerate(H):T[i+j]+=x*y
    T[0]-=D
    assert sum(map(abs,T))<D and not any(T[:len(H)])
    return sum(map(abs,T)),len(H)*len(F)
def trial_gcd(J):
    return max(v for v in range(1,min(J)+1) if all(x%v==0 for x in J))
def offsets():
    rows=[];certs=[]
    for mask in range(1,1<<10):
        J=tuple(i+1 for i in range(10) if mask>>i&1)
        if len(J)<2:continue
        g=timed('gcd',gcd,*J)
        assert g==timed('trial_gcd',trial_gcd,J)
        j2=tuple(j//g for j in J)
        row=dict(mask=mask,g=g)
        for key,L in [('raw',J),('split',j2)]:
            m,D,H=timed(key+'_search',search,L)
            assert not (key=='raw' and g>1 and H)
            e,v=timed(key+'_verify',verify,L,D,H) if H else (-1,0)
            row.update({key+'_'+i:z for i,z in dict(terms=m,failed=m-int(bool(H)),success=int(bool(H)),bits=D.bit_length(),hbits=max([abs(h).bit_length() for h in H],default=0),updates=m*(max(L)-1),check_products=v).items()})
            if H and key=='split':certs.append(dict(J=J,g=g,reduced=L,H=H,D=D,norm=e))
        rows.append(row)
    table('offsets',rows);write('certificates',certs)
    totals={}
    for group,rs in [('all',rows),('g1',[r for r in rows if r['g']==1]),('g2plus',[r for r in rows if r['g']!=1])]:
        totals[group]=dict(count=len(rs))
        for key in ('raw','split'):
            totals[group][key]={f:(max if f in ('bits','hbits') else sum)(r[key+'_'+f] for r in rs) for f in ('terms','failed','success','bits','hbits','updates','check_products')}
            totals[group][key]['longest_pass']=max([r[key+'_terms'] for r in rs if r[key+'_success']],default=0)
    return totals
def main():
    for freeze in ('SELECTION','FIRST','DESIGN','CODE'):
        for line in Path(freeze+'.sha256').read_text().splitlines():
            digest,file=line.split('  ')
            assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest
    t=clock()
    out=dict(divisors=divisors(),offsets=offsets())
    write('results',out)
    write('times',dict(ns=timings,full_ns=clock()-t,python=sys.version,platform=platform.platform()))
    print(json.dumps(out,indent=1))
if __name__=='__main__':main()
