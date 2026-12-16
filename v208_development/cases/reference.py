"""Independent finite/combinatorial formulas; no psolve imports."""
import itertools,math,json
from pathlib import Path
def count_residue(lo,hi,r,p):return (hi-r)//p-(lo-1-r)//p
def residue_total(lo,hi,p,good,weight):
    return sum(count_residue(lo,hi,r,p)*weight(r) for r in range(p) if good(r))
def progressive(lo,hi,r,p):
    a=lo+(r-lo)%p;n=max(0,(hi-a)//p+1)
    return n,n*a*a+a*p*n*(n-1)+p*p*n*(n-1)*(2*n-1)//6
def conditional(hi,ys,bound,p,residue,offset):
    n=s=0
    for y in ys:
        for r in range(p):
            if (r*y+offset(y))%p==residue:
                m,z=progressive(1,min(hi,bound//y),r,p);n+=m;s+=z+2*y*m
    return n,s
c1=sum(sum(q)==82 for q in itertools.combinations(range(1,25),7))
c2=sum(sum(x*x-3*x for x in q) for q in itertools.combinations(range(1,23),5) if sum(q)<=49)
c3=max(sum(x*x-2*x for x in q) for q in itertools.combinations(range(1,22),4) if sum(q)<=38)
c4=sum(math.comb(23,k)*math.comb(23-k,19-2*k) for k in range(10) if 0<=19-2*k<=23-k)
c5=residue_total(-260000007,750000011,83,lambda x:(x*x+3*x+2)%83==12,lambda x:1)
c6=residue_total(-180000013,230000019,17*19,lambda x:(x*x+2*x)%17==3,lambda x:(x*x+7*x+4)%19)
c7=conditional(78000001,range(2,15),98000011,31,8,lambda y:3)[0]
c8=conditional(19000001,range(1,12),31000000,23,7,lambda y:y)[1]
n1,s1=progressive(1,1000001,4,17);n2,s2=progressive(1,1000001,3,19)
c9=n2*s1-n1*s2
c10=False
c11=max(sum((i+1)*x for i,x in enumerate(q)) for q in itertools.permutations(range(1,8)) if q[0]+q[1]==8)
c12=2**20*sum(math.comb(20,k)*math.comb(20-k,14-2*k) for k in range(8) if 0<=14-2*k<=20-k)
answers=[c1,c2,c3,c4,c5,c6,c7,c8,c9,c10,c11,c12]
Path(__file__).with_name('references.json').write_text(json.dumps({f'{i:02}':{'answer':v} for i,v in enumerate(answers,1)},indent=1)+'\n')
