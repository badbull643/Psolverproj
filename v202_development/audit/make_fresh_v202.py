"""Post-source-freeze same-author targeted literal inputs; no answers."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Maximize 6x+4y-(x-y)^2 for x,y in [-4,4], x²+y²≤2 and 2x²+y²≤3.",dict(L=-4,H=4,I=0,J=1,A=6,B=4,P=2,C=2,D=3),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J]-(q[I]-q[J])**P,q[I]**P+q[J]**P<=C and C*q[I]**P+q[J]**P<=D)"),
("Minimize -6x-4y-6z+(x-y)^2 over [-6,6]^3 with x²+y²+z²≤6 and 2x²+y²+(z-1)²≤4.",dict(L=-6,H=6,I=0,J=1,K=2,A=6,B=4,P=2,C=1),"minimum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),-A*q[I]-B*q[J]-A*q[K]+(q[I]-q[J])**P,q[I]**P+q[J]**P+q[K]**P<=A and P*q[I]**P+q[J]**P+(q[K]-C)**P<=B)"),
("Maximize x+y for x,y in [-4,4], subject to x+y+(x-1)^4+(y-2)^2≤3.",dict(L=-4,H=4,I=0,J=1,A=1,B=2,P=4,D=3),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+q[J],q[I]+q[J]+(q[I]-A)**P+(q[J]-B)**B<=D)"),
("Maximize x^4 for x in [1,4] with x^4≤16.",dict(L=1,H=4,P=4,D=16),"maximum(x,reals(L,H),x**P,x**P<=D)"),
("Maximize 9-((x-1)^2+(y+1)^2)^2 over [-4,4]^2.",dict(L=-4,H=4,I=0,J=1,A=1,B=9,P=2),"maximum(q,tuples(reals(L,H),reals(L,H)),B-((q[I]-A)**P+(q[J]+A)**P)**P,True)"),
("Maximize x+y-(x-1)^2 over [-5,5]^2 subject to x+y=3.",dict(L=-5,H=5,I=0,J=1,A=1,P=2,C=3),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+q[J]-(q[I]-A)**P,q[I]+q[J]==C)"),
("Minimize 3(x-2)^4+2(y+1)^2-5 over [-5,5]^2.",dict(L=-5,H=5,I=0,J=1,A=3,B=2,P=4,C=1,D=5),"minimum(q,tuples(reals(L,H),reals(L,H)),A*(q[I]-B)**P+B*(q[J]+C)**B-D,True)"),
("Maximize 4x+2y-(x-y)^4 over [-4,4]^2 with x²+y²≤2 and x≤1.",dict(L=-4,H=4,I=0,J=1,A=4,B=2,P=4,C=1),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J]-(q[I]-q[J])**P,q[I]**B+q[J]**B<=B and q[I]<=C)"),
("Count integer pairs in [-10,10]^2 with x+y=4 or x-y=3.",dict(L=-10,H=10,I=0,J=1,A=4,B=3),"count(q,tuples(integers(L,H),integers(L,H)),q[I]+q[J]==A or q[I]-q[J]==B)"),
("Sum i²-j for 1≤i≤12 and -3≤j≤8, integer.",dict(L=1,H=12,A=-3,B=8,P=2),"total(i,integers(L,H),total(j,integers(A,B),i**P-j,True),True)"),
("Maximize x+y over [-5,5]^2 subject to x²+y²≤3.",dict(L=-5,H=5,I=0,J=1,P=2,C=3),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+q[J],q[I]**P+q[J]**P<=C)"),
("Minimize 7+2(x-3)^2 for -8≤x≤9.",dict(L=-8,H=9,A=7,B=2,C=3,P=2),"minimum(x,reals(L,H),A+B*(x-C)**P,True)"),
]
def main():
    p=ROOT/'cases/v202_fresh';p.mkdir();jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        key=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term));dest=p/(key+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v202_fresh',id=key,input=str(dest.relative_to(ROOT)),statement=statement,cap=300000,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v202_jobs.json',jobs)
if __name__=='__main__':main()
