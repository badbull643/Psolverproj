"""Same-author literals written only after remote V199 source freeze."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Count integer pairs in [-710,710] by [-460,460] with (x+3)^2+2(y-5)^2<=1950 or (x+2y=83 and y>=-40).",dict(H=710,N=460,a=3,b=5,p=2,k=1950,c=83,l=-40,I=0,J=1),"count(s,tuples(integers(-H,H),integers(-N,N)),(s[I]+a)**p+p*(s[J]-b)**p<=k or (s[I]+p*s[J]==c and s[J]>=l))"),
("Sum 3x-2y^2 on integer pairs in [-355,355]^2 satisfying 4x^2+3y^2<=1237 or 2x-y=29.",dict(H=355,a=3,b=2,c=4,k=1237,r=29,I=0,J=1),"total(s,tuples(integers(-H,H),integers(-H,H)),a*s[I]-b*s[J]**b,c*s[I]**b+a*s[J]**b<=k or b*s[I]-s[J]==r)"),
("Minimize 5x-3y^2 on integer pairs [-290,290]^2 where 5x^2+2(y-7)^2<=317 or 3x+y=17.",dict(H=290,a=5,b=3,p=2,d=7,k=317,r=17,I=0,J=1),"minimum(s,tuples(integers(-H,H),integers(-H,H)),a*s[I]-b*s[J]**p,a*s[I]**p+p*(s[J]-d)**p<=k or b*s[I]+s[J]==r)"),
("Maximize 2x-y on integer pairs [-410,410]^2 where 3(x-4)^2+y^2<=689 or x-y=25.",dict(H=410,a=3,b=4,p=2,k=689,r=25,I=0,J=1),"maximum(s,tuples(integers(-H,H),integers(-H,H)),p*s[I]-s[J],a*(s[I]-b)**p+s[J]**p<=k or s[I]-s[J]==r)"),
("Does an integer pair in [-500,500]^2 satisfy (x^2+3y^2<=23 or x+2y=109) and x-y=6?",dict(H=500,p=2,a=3,k=23,r=109,c=6,I=0,J=1),"exists(s,tuples(integers(-H,H),integers(-H,H)),(s[I]**p+a*s[J]**p<=k or s[I]+p*s[J]==r) and s[I]-s[J]==c)"),
("Count integer pairs in [-395,395]^2 where both x+y is nonnegative and at least one of x^2+2y^2<=201, x-2y=8, 3x+y=-23 holds.",dict(H=395,p=2,k=201,a=8,b=3,r=-23,z=0,I=0,J=1),"count(s,tuples(integers(-H,H),integers(-H,H)),s[I]+s[J]>=z and (s[I]**p+p*s[J]**p<=k or s[I]-p*s[J]==a or b*s[I]+s[J]==r))"),
("Count integers from -250000 to 250000 that do not satisfy both x^2>441 and (x-3)^2>169.",dict(H=250000,p=2,a=441,b=3,c=169),"count(x,integers(-H,H),not (x**p>a and (x-b)**p>c))"),
("Sum 2x+3y over integer pairs [-360,360]^2 satisfying (x+y=12 or x-y=-9) and x^2+y^2<=510.",dict(H=360,p=2,a=3,b=12,c=-9,k=510,I=0,J=1),"total(s,tuples(integers(-H,H),integers(-H,H)),p*s[I]+a*s[J],(s[I]+s[J]==b or s[I]-s[J]==c) and s[I]**p+s[J]**p<=k)"),
("Count integer triples x,y,z in [-30,30]^3 satisfying x^2+y^2+2z^2<=64 or (x+y=8 and z=2).",dict(H=30,p=2,k=64,r=8,I=0,J=1,K=2),"count(s,tuples(integers(-H,H),integers(-H,H),integers(-H,H)),s[I]**p+s[J]**p+p*s[K]**p<=k or (s[I]+s[J]==r and s[K]==p))"),
("Minimize x^2+y^2 among integer pairs [-175,175]^2 with either x+y=400 or 3x-y=7.",dict(H=175,p=2,c=400,a=3,b=7,I=0,J=1),"minimum(s,tuples(integers(-H,H),integers(-H,H)),s[I]**p+s[J]**p,s[I]+s[J]==c or a*s[I]-s[J]==b)"),
("Count integer pairs in [-285,285]^2 with 2x^2+5y^2<=1730 and x-y congruent to 4 modulo 9.",dict(H=285,p=2,a=5,k=1730,r=4,m=9,I=0,J=1),"count(s,tuples(integers(-H,H),integers(-H,H)),p*s[I]**p+a*s[J]**p<=k and (s[I]-s[J])%m==r)"),
("Find the maximum of 38-3(x-2)^2 for real x between -13 and 8.",dict(L=-13,H=8,k=38,a=3,b=2,p=2),"maximum(x,reals(L,H),k-a*(x-b)**p,True)")
]
def main():
    p=ROOT/'cases/v199_fresh';p.mkdir()
    jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        name=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term));dest=p/(name+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v199_fresh',id=name,cap=300000,input=str(dest.relative_to(ROOT)),statement=statement,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v199_jobs.json',jobs)
if __name__=='__main__':main()
