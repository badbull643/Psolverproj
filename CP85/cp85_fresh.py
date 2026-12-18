"""Probe the frozen schedules after the transfer follow-up."""
from math import comb,prod
from cp85_experiment import prefix,judge,Research,trial,wire,restore,SEEDS,CAP,dump
from cp85_worlds import orbit,weighted,divisors
from verify_cp85 import status,read,forecast,check

FRESH=[
 ('graphs','complete bipartite plus matching',lambda n:n*(n+1)+n),
 ('graphs','unordered triples',lambda n:comb(n+1,3)),
 ('logic','nine symbols',lambda n:9**n),
 ('logic','mixed alphabets',lambda n:2*5**n),
 ('counting','even double factorial',lambda n:prod(range(2,2*n+1,2))),
 ('counting','ordered compositions',lambda n:2**max(n-1,0)),
 ('geometry','centered hexagons',lambda n:3*n*(n+1)+1),
 ('geometry','offset cubes',lambda n:(n+3)**3),
 ('number theory','sum odd squares',lambda n:sum((2*k+1)**2 for k in range(n))),
 ('number theory','even divisor sums',lambda n:sum(k for k in divisors(n+1) if k%2==0)),
 ('linear algebra','determinant with diagonal 3',lambda n:orbit(3,-1,1,3,n)),
 ('linear algebra','determinant with diagonal 7',lambda n:orbit(7,-1,1,7,n)),
 ('dynamics','signed doubling',lambda n:(-2)**n),
 ('dynamics','additive step',lambda n:orbit(1,1,11,13,n)),
 ('sets','marked subset per block',lambda n:weighted(n,lambda k:k*2**(k-1))),
 ('sets','singleton or blank per block',lambda n:weighted(n,lambda k:k+1))]


def main():
    out={}
    for seed in SEEDS:
        s=Research.load(read(seed))
        plan=restore(read('revision')[str(seed)]['chosen'])
        out[seed]={}
        for label,search,bank,cap in [
          ('initial',Research().plan,s.bank,CAP),
          ('online',s.plan,s.bank,CAP),
          ('revised',plan,s.bank,CAP),
          ('empty4',Research().plan,[],4*CAP)]:
            rows=[]
            for t in FRESH:
                p,c,j=trial(prefix(t),bank,search,cap)
                rows.append((t[1],judge(t,p,bank),p,c,j))
            out[seed][label]=wire(tuple(rows))
    dump('fresh',out)
    verify()


def verify():
    for seed in SEEDS:
        s=Research.load(read(seed))
        parents=[]
        for m in s.bank: parents.append(forecast(m,parents))
        rec=read('revision')[str(seed)]
        records=restore(rec['records'])
        check(restore(rec['chosen'])==max(records,key=lambda t:(t[0],-t[1]))[2])
        from verify_cp85 import audit_exam
        from collections import Counter
        print(seed,'revision',[audit_exam(rec[k],parents,CAP if k!='larger' else 4*CAP,Counter())
                               for k in ('revised','copies','larger')])
        for label,w in read('fresh')[str(seed)].items():
            rows=restore(w)
            check(len(rows)==len(FRESH))
            for t,(name,st,p,c,j) in zip(FRESH,rows):
                check(name==t[1] and st==status(p,[] if label=='empty4' else parents,t))
                check(0<c<=(4*CAP if label=='empty4' else CAP))
            print(label,sum(z[1]=='ok' for z in rows),sum(z[3] for z in rows))


if __name__=='__main__': main()
