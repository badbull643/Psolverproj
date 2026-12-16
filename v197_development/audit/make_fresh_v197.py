"""Same-author fresh literal statements after V197 learned-library freeze."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Count pairs x in [-660,660], y in [-420,420] with 3(x-6)^2+2(y+4)^2<=16801, xy divisible by 13 and x+2y congruent to 3 modulo 11.",dict(L=-660,H=660,A=-420,B=420,p=2,a=3,b=2,h=6,k=4,z=16801,m=13,n=11,r=3,u=0,I=0,J=1),"count(s,tuples(integers(L,H),integers(A,B)),a*(s[I]-h)**p+b*(s[J]+k)**p<=z and s[I]*s[J]%m==u and (s[I]+b*s[J])%n==r)"),
("Count integer pairs from [-510,510] and [-390,390] satisfying 5x^2+7y^2<=21509 and x-3y congruent to 4 modulo 17.",dict(H=510,N=390,p=2,a=5,b=7,h=21509,c=3,m=17,r=4,I=0,J=1),"count(q,tuples(integers(-H,H),integers(-N,N)),a*q[I]**p+b*q[J]**p<=h and (q[I]-c*q[J])%m==r)"),
("Sum x^2+2y over integer pairs in [-335,335]^2 with x^4+3y^2<=24577 and x+y divisible by 7.",dict(H=335,p=2,q=4,c=3,k=24577,m=7,z=0,I=0,J=1),"total(s,tuples(integers(-H,H),integers(-H,H)),s[I]**p+p*s[J],s[I]**q+c*s[J]**p<=k and (s[I]+s[J])%m==z)"),
("Find the minimum of 2x^2-5y over integer pairs in [-390,390]^2 satisfying 4x^2+3(y-7)^2<=691 and x+y>=8.",dict(H=390,p=2,a=4,b=3,h=7,k=691,c=5,r=8,I=0,J=1),"minimum(s,tuples(integers(-H,H),integers(-H,H)),p*s[I]**p-c*s[J],a*s[I]**p+b*(s[J]-h)**p<=k and s[I]+s[J]>=r)"),
("Count integer triples x,y,z in [-48,48], [-24,24], [-32,32] with 3x^2+y^2+4z^2<=98 and x-2y+z congruent to 1 modulo 7.",dict(A=48,B=24,C=32,p=2,a=3,b=4,k=98,m=7,r=1,I=0,J=1,K=2),"count(s,tuples(integers(-A,A),integers(-B,B),integers(-C,C)),a*s[I]**p+s[J]**p+b*s[K]**p<=k and (s[I]-p*s[J]+s[K])%m==r)"),
("Count positive x,y in 1 through 130 with x*y<=183 and x+y congruent to 2 modulo 9.",dict(L=1,H=130,k=183,m=9,r=2,I=0,J=1),"count(s,tuples(integers(L,H),integers(L,H)),s[I]*s[J]<=k and (s[I]+s[J])%m==r)"),
("Count pairs from [-305,305]^2 satisfying 3x^2+2y^2<=157 or x+4y=37.",dict(H=305,p=2,a=3,b=2,k=157,c=4,h=37,I=0,J=1),"count(s,tuples(integers(-H,H),integers(-H,H)),a*s[I]**p+b*s[J]**p<=k or s[I]+c*s[J]==h)"),
("Count permutations of 1 through 8 whose first entry exceeds the fifth and whose second plus sixth is at most 8.",dict(L=1,H=8,I=0,J=4,K=1,Q=5,k=8),"count(s,permutations(integers(L,H)),s[I]>s[J] and s[K]+s[Q]<=k)"),
("Count five-element subsets of integers 2 through 18 whose element sum is 44.",dict(L=2,H=18,n=5,k=44),"count(s,subsets(integers(L,H),n),total(x,s,x,True)==k)"),
("Sum i^2*j for i in 2 through 31 and j in 1 through 19 with i congruent to 2 modulo 4 and j odd.",dict(L=2,H=31,A=1,B=19,p=2,m=4,r=2,u=1),"total(i,integers(L,H),total(j,integers(A,B),i**p*j,j%p==u),i%m==r)"),
("Count length-five sequences from integers 1 through 5 with first and fourth entries equal, and last entry larger than the second.",dict(L=1,H=5,n=5,I=0,J=3,K=4,Q=1),"count(s,sequences(integers(L,H),n),s[I]==s[J] and s[K]>s[Q])"),
("Find the maximum of 21-2(x+4)^2 for real x between -9 and 7.",dict(L=-9,H=7,k=21,a=2,h=4,p=2),"maximum(x,reals(L,H),k-a*(x+h)**p,True)")
]
def main():
    p=ROOT/'cases/v197_fresh';p.mkdir()
    jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        name=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term))
        dest=p/(name+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v197_fresh',id=name,cap=300000,input=str(dest.relative_to(ROOT)),statement=statement,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v197_jobs.json',jobs)
if __name__=='__main__':main()
