"""Post-source-freeze authored literal statements. No solve or reference call."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Count integer pairs in [-400,400]^2 satisfying 2x^4+5y^2=3202 and x-y<=7.",dict(N=400,a=2,b=5,k=3202,p=4,q=2,I=0,J=1,c=7),"count(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]**p+b*t[J]**q==k and t[I]-t[J]<=c)"),
("Count integer pairs in [-300,300]^2 with 3x^2-4xy+5y^2<=113 and x+y>2.",dict(N=300,a=3,b=4,c=5,p=2,k=113,h=2,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]**p-b*t[I]*t[J]+c*t[J]**p<=k and t[I]+t[J]>h)"),
("Count integer pairs in [-350,350]^2 with x^2+2y^2<197 and x congruent to 1 modulo 4.",dict(N=350,a=2,p=2,k=197,r=1,m=4,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+a*t[J]**p<k and t[I]%m==r)"),
("Sum x^2-2y over integer pairs in [-250,250]^2 with 4x^2+9y^2<=441 and x>=-3.",dict(N=250,a=4,b=9,p=2,k=441,c=2,h=-3,I=0,J=1),"total(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p-c*t[J],a*t[I]**p+b*t[J]**p<=k and t[I]>=h)"),
("Count triples of integers in [-40,40]^3 with x^2+2y^2+3z^2=142 and x+y+z>=0.",dict(N=40,a=2,b=3,p=2,k=142,h=0,I=0,J=1,K=2),"count(t,tuples(integers(-N,N),integers(-N,N),integers(-N,N)),t[I]**p+a*t[J]**p+b*t[K]**p==k and t[I]+t[J]+t[K]>=h)"),
("Does an integer pair in [-600,600]^2 satisfy x^2+5y^2=-3?",dict(N=600,a=5,p=2,k=-3,I=0,J=1),"exists(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+a*t[J]**p==k)"),
("Count integer pairs in [-500,500]^2 with 2x-3y=16 and y^2<=77.",dict(N=500,a=2,b=3,k=16,p=2,h=77,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]-b*t[J]==k and t[J]**p<=h)"),
("Count integer pairs in [-500,500]^2 with x^3+2y^2<=-418 and x>=-15 and y>=-12.",dict(N=500,p=3,a=2,q=2,k=-418,h=-15,g=-12,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+a*t[J]**q<=k and t[I]>=h and t[J]>=g)"),
("Count integer pairs in [-250,250]^2 satisfying (x-4)^2+2(y+3)^2<=93 and x+y>=-2.",dict(N=250,a=4,b=3,c=2,p=2,k=93,h=-2,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),(t[I]-a)**p+c*(t[J]+b)**p<=k and t[I]+t[J]>=h)"),
("Find the maximum of 3x-2y over integer pairs in [-200,200]^2 with x^2+4y^2<=222.",dict(N=200,a=3,b=2,c=4,p=2,k=222,I=0,J=1),"maximum(t,tuples(integers(-N,N),integers(-N,N)),a*t[I]-b*t[J],t[I]**p+c*t[J]**p<=k)"),
("Count integers in [-5000,5000] with x^4-3x^2<1800 and x not congruent to 2 modulo 5.",dict(N=5000,p=4,q=2,a=3,k=1800,r=2,m=5),"count(x,integers(-N,N),x**p-a*x**q<k and x%m!=r)"),
("Count integer pairs in [-180,180]^2 satisfying x^2+y^2<=64 or x+y=11.",dict(N=180,p=2,k=64,h=11,I=0,J=1),"count(t,tuples(integers(-N,N),integers(-N,N)),t[I]**p+t[J]**p<=k or t[I]+t[J]==h)"),
("Count length-five permutations of 1 through 5 whose first entry is smaller than their last.",dict(L=1,N=5,I=0,J=4),"count(t,permutations(integers(L,N)),t[I]<t[J])"),
("Check whether all integers from -23 through 23 have square at least zero.",dict(N=23,p=2,z=0),"forall(x,integers(-N,N),x**p>=z)"),
("Sum i*j for i and j each from 1 through 24 with i even and j congruent to 2 modulo 3.",dict(L=1,N=24,two=2,three=3,z=0),"total(i,integers(L,N),total(j,integers(L,N),i*j,j%three==two),i%two==z)"),
("Find the maximum of 7x-3x^2 over integers from -31 through 31.",dict(N=31,a=7,b=3,p=2),"maximum(x,integers(-N,N),a*x-b*x**p)")
]
def main():
    path=ROOT/'cases/v194_fresh';path.mkdir()
    jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        name=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term))
        dest=path/(name+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v194_fresh',id=name,cap=300000,input=str(dest.relative_to(ROOT)),statement=statement,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v194_jobs.json',jobs)
if __name__=='__main__':main()
