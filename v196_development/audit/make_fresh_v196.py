"""Fresh literal statements authored after source freeze. No solver/reference calls."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Count integer pairs in [-440,440]^2 satisfying 3x²+5y²<=14801, xy divisible by 17, and x-y congruent to 2 modulo 9.",dict(N=440,a=3,b=5,p=2,k=14801,m=17,n=9,r=2,z=0,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]**p+b*t[J]**p<=k and (t[I]*t[J])%m==z and (t[I]-t[J])%n==r)"),
("Count x in [-900,900] and y in [-160,160] with 2x²+3y²=5003 and 2x+y<31.",dict(N=900,H=160,a=2,b=3,p=2,k=5003,c=31,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-H,H)),a*t[I]**p+b*t[J]**p==k and a*t[I]+t[J]<c)"),
("Count pairs in [-360,360]^2 with (x-3)^4+5(y+4)^2<=8023 and x+y>=-11.",dict(N=360,a=3,b=4,c=5,p=4,q=2,k=8023,h=-11,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),(t[I]-a)**p+c*(t[J]+b)**q<=k and t[I]+t[J]>=h)"),
("Sum 3x²-y over [-380,380]^2 where 2x²+y²<1024 and x+y congruent to 1 mod 5.",dict(N=380,a=3,b=2,k=1024,m=5,r=1,I=0,J=1),"total(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]**b-t[J],b*t[I]**b+t[J]**b<k and (t[I]+t[J])%m==r)"),
("Find the maximum of 4x-3y² over [-480,480]^2 satisfying x²+3y²<=493 and x-y<=11.",dict(N=480,a=4,b=3,p=2,k=493,h=11,I=0,J=1),"maximum(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]-b*t[J]**p,t[I]**p+b*t[J]**p<=k and t[I]-t[J]<=h)"),
("Count integer pairs in [-550,550]^2 with x²+8xy+17y²<=85 and (x+y) divisible by 3.",dict(N=550,p=2,a=8,b=17,k=85,m=3,z=0,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+a*t[I]*t[J]+b*t[J]**p<=k and (t[I]+t[J])%m==z)"),
("Count triples in [-31,31]^3 satisfying x²+2y²+5z²<=84 and x+y-z congruent to 2 modulo 5.",dict(N=31,p=2,a=2,b=5,k=84,r=2,I=0,J=1,K=2),"count(t,tuples(integers(-N,N),integers(-N,N),integers(-N,N)),t[I]**p+a*t[J]**p+b*t[K]**p<=k and (t[I]+t[J]-t[K])%b==r)"),
("Count pairs in [-310,310]^2 satisfying x²+y²<=121 or 2x-y=9.",dict(N=310,p=2,k=121,h=9,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+t[J]**p<=k or p*t[I]-t[J]==h)"),
("Count x,y from 1 to 50 satisfying x+y<=57 and x-y congruent to 2 mod 7.",dict(L=1,N=50,k=57,m=7,r=2,I=0,J=1),"count(t,tuples(integers(L,N),integers(L,N)),t[I]+t[J]<=k and (t[I]-t[J])%m==r)"),
("Count permutations of 1 through 7 whose second entry exceeds the first and whose last entry is less than the third.",dict(L=1,H=7,I=0,J=1,K=2,Q=6),"count(t,permutations(integers(L,H)),t[J]>t[I] and t[Q]<t[K])"),
("Count four-element subsets of integers 1 through 17 whose elements sum to 39.",dict(L=1,H=17,k=4,t=39),"count(q,subsets(integers(L,H),k),total(u,q,u,True)==t)"),
("Choose a subset of integers 1 through 76 with no distinct members at distances 2 or 5; maximize total weight 1+i mod 4.",dict(L=1,H=76,a=2,b=5,m=4,u0=1),"maximum(q,subsets(integers(L,H)),total(i,q,u0+i%m,True),forall(u,q,forall(v,q,u==v or (abs(u-v)!=a and abs(u-v)!=b))))"),
("Sum i*j² for i from 1 to 21, j from 1 to 23, i odd and j divisible by 3.",dict(L=1,H=21,N=23,p=2,m=3,r=1,z=0),"total(i,integers(L,H),total(j,integers(L,N),i*j**p,j%m==z),i%p==r)"),
("Count sequences of length 6 over 0 through 3 whose first entry differs from last and whose second entry plus third is 4.",dict(L=0,H=3,n=6,I=0,J=1,K=2,Q=5,s=4),"count(t,sequences(integers(L,H),n),t[I]!=t[Q] and t[J]+t[K]==s)"),
("Sum the sixth powers of integers from 1 to 240.",dict(L=1,H=240,p=6),"total(x,integers(L,H),x**p,True)"),
("Find the maximum of 17-(x-3)^2 for real x from -12 to 12.",dict(N=12,k=17,h=3,p=2),"maximum(x,reals(-N,N),k-(x-h)**p,True)")
]
def main():
    path=ROOT/'cases/v196_fresh';path.mkdir()
    jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        name=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term))
        dest=path/(name+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v196_fresh',id=name,cap=300000,input=str(dest.relative_to(ROOT)),statement=statement,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v196_jobs.json',jobs)
if __name__=='__main__':main()
