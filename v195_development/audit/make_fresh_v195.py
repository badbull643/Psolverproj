"""Literal statements authored after source freeze. No solver/reference run."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Count integer pairs x,y from -430 through 430 with 2x²+7y²<=19845, xy divisible by 11 and x+y congruent to 3 modulo 7.",dict(N=430,a=2,b=7,p=2,k=19845,m=11,n=7,r=3,z=0,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]**p+b*t[J]**p<=k and (t[I]*t[J])%m==z and (t[I]+t[J])%n==r)"),
("Count integer pairs x in [-800,800], y in [-120,120] with x²+4y²=2704 and 3x-2y>=-19.",dict(N=800,H=120,p=2,a=4,b=3,c=2,k=2704,h=-19,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-H,H)),t[I]**p+a*t[J]**p==k and b*t[I]-c*t[J]>=h)"),
("Sum x²+2y² over integer pairs in [-310,310]² where x²+3y²<=786 and x-y congruent to 1 mod 6.",dict(N=310,p=2,a=2,b=3,k=786,m=6,r=1,I=0,J=1),"total(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+a*t[J]**p,t[I]**p+b*t[J]**p<=k and (t[I]-t[J])%m==r)"),
("Find the minimum of 5x+2y² over integer pairs in [-350,350]² satisfying x²+2y²<=361 and x+y>=-5.",dict(N=350,p=2,a=5,b=2,k=361,h=-5,I=0,J=1),"minimum(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]+b*t[J]**p,t[I]**p+b*t[J]**p<=k and t[I]+t[J]>=h)"),
("Count integer triples from -32 to 32 with 2x²+3y²+z²<=63 and x+y+z divisible by 4.",dict(N=32,p=2,a=2,b=3,k=63,m=4,z=0,I=0,J=1,K=2),"count(t,tuples(integers(-N,N),integers(-N,N),integers(-N,N)),a*t[I]**p+b*t[J]**p+t[K]**p<=k and (t[I]+t[J]+t[K])%m==z)"),
("Count integer pairs in [-480,480]² with (x+5)^4+2(y-7)^2<=5200 and x-y<9.",dict(N=480,a=5,b=7,p=4,q=2,k=5200,h=9,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),(t[I]+a)**p+q*(t[J]-b)**q<=k and t[I]-t[J]<h)"),
("Does an integer pair in [-900,900]² have x²+2y²=607 and x+y congruent to 4 modulo 9?",dict(N=900,p=2,k=607,m=9,r=4,I=0,J=1),"exists(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+p*t[J]**p==k and (t[I]+t[J])%m==r)"),
("Count integer pairs in [-500,500]² where x²+10xy+26y²<=100 and x+y>=0.",dict(N=500,p=2,a=10,b=26,k=100,z=0,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+a*t[I]*t[J]+b*t[J]**p<=k and t[I]+t[J]>=z)"),
("Count integer pairs in [-250,250]² satisfying x²+y²<=100 or x-y=13.",dict(N=250,p=2,k=100,h=13,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+t[J]**p<=k or t[I]-t[J]==h)"),
("Sum x³-2x over integers in [-9000,9000] where x²<=12345 and x congruent to 2 mod 7.",dict(N=9000,p=3,q=2,k=12345,r=2,m=7),"total(x,integers(-N,N),x**p-q*x,x**q<=k and x%m==r)"),
("Count integer pairs in [-85,85]² with xy=84 and x²+y²<4000.",dict(N=85,k=84,p=2,h=4000,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]*t[J]==k and t[I]**p+t[J]**p<h)"),
("Count integer pairs in [-120,120]² with x²+y²<=121 and xy not divisible by 3.",dict(N=120,p=2,k=121,m=3,z=0,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+t[J]**p<=k and (t[I]*t[J])%m!=z)"),
("Count permutations of 1 through 6 whose first entry is greater than both second and last.",dict(L=1,N=6,I=0,J=1,K=5),"count(t,permutations(integers(L,N)),t[I]>t[J] and t[I]>t[K])"),
("Sum i²+ij for i from 1 to 17 and j from 1 to 19, with j even.",dict(L=1,N=17,H=19,p=2,z=0),"total(i,integers(L,N),total(j,integers(L,H),i**p+i*j,j%p==z),i>=L)"),
("Are all integers from -41 to 46 such that x²+2x+1 is nonnegative?",dict(L=-41,H=46,p=2,u=1,z=0),"forall(x,integers(L,H),x**p+p*x+u>=z)"),
("Sum the fifth powers of integers 1 to 400.",dict(L=1,H=400,p=5),"total(x,integers(L,H),x**p,x>=L)")
]
def main():
    path=ROOT/'cases/v195_fresh';path.mkdir()
    jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        name=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term))
        dest=path/(name+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v195_fresh',id=name,cap=300000,input=str(dest.relative_to(ROOT)),statement=statement,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v195_jobs.json',jobs)
if __name__=='__main__':main()
