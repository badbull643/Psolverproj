"""Targeted same-author test literals, authored after solver/harness freeze."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Maximize 17-(2x-y-1)^4-(x+y-5)^2 on [-6,6]^2.",dict(L=-6,H=6,I=0,J=1,A=17,B=2,C=1,D=5,P=4),"maximum(q,tuples(reals(L,H),reals(L,H)),A-(B*q[I]-q[J]-C)**P-(q[I]+q[J]-D)**B,True)"),
("Minimize 9+(x-y+2z-4)^6+(x+y-4)^2+(z-2)^2 on [-5,5]^3.",dict(L=-5,H=5,I=0,J=1,K=2,A=9,B=2,C=4,P=6),"minimum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A+(q[I]-q[J]+B*q[K]-C)**P+(q[I]+q[J]-C)**B+(q[K]-B)**B,True)"),
("Maximize 6x+2y-(x+y-2)^4 where x²+y²≤2, x≤1, x,y∈[-4,4].",dict(L=-4,H=4,I=0,J=1,A=6,B=2,C=1,P=4),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J]-(q[I]+q[J]-B)**P,q[I]**B+q[J]**B<=B and q[I]<=C)"),
("Maximize x+2y subject to x+2y+(x-y+1)^4+(x+y-3)^2≤5 on [-5,5]^2.",dict(L=-5,H=5,I=0,J=1,A=5,B=2,C=1,D=3,P=4),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+B*q[J],q[I]+B*q[J]+(q[I]-q[J]+C)**P+(q[I]+q[J]-D)**B<=A)"),
("Minimize 4+(x²+y²-13)^2+(2x-y-1)^2 in [0,5]^2.",dict(L=0,H=5,I=0,J=1,A=4,B=2,C=13,D=1),"minimum(q,tuples(reals(L,H),reals(L,H)),A+(q[I]**B+q[J]**B-C)**B+(B*q[I]-q[J]-D)**B,True)"),
("Minimize x^4 y²+x² y^4+64-12x² y² in [0,4]^2.",dict(L=0,H=4,I=0,J=1,P=4,Q=2,C=64,A=12),"minimum(q,tuples(reals(L,H),reals(L,H)),q[I]**P*q[J]**Q+q[I]**Q*q[J]**P+C-A*q[I]**Q*q[J]**Q,True)"),
("Sum 3i²-2j+1 for -3≤i≤11 and 2≤j≤8.",dict(L=-3,H=11,A=2,B=8,P=2,C=3,D=1),"total(i,integers(L,H),total(j,integers(A,B),C*i**P-A*j+D,True),True)"),
("Count integer pairs in [-10,10]^2 with x+2y=4 or x-y=3.",dict(L=-10,H=10,I=0,J=1,B=2,A=4,C=3),"count(q,tuples(integers(L,H),integers(L,H)),q[I]+B*q[J]==A or q[I]-q[J]==C)"),
("Maximize 3x+4y over x²+y²≤1 in [-2,2]^2.",dict(L=-2,H=2,I=0,J=1,A=3,B=4,P=2,C=1),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J],q[I]**P+q[J]**P<=C)"),
("Does an integer -12≤i≤12 satisfy i²=81?",dict(L=-12,H=12,P=2,A=81),"exists(i,integers(L,H),i**P==A)"),
("Sum (i+j)^3 from 1≤i≤12 and -2≤j≤5.",dict(L=1,H=12,A=-2,B=5,P=3),"total(i,integers(L,H),total(j,integers(A,B),(i+j)**P,True),True)"),
("Minimize 13+2(x-3)^2 on [-8,9].",dict(L=-8,H=9,A=13,B=2,C=3),"minimum(x,reals(L,H),A+B*(x-C)**B,True)"),
]
def main():
    p=ROOT/'cases/v204_fresh';p.mkdir();jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        key=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term));dest=p/(key+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v204_fresh',id=key,input=str(dest.relative_to(ROOT)),statement=statement,cap=300000,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v204_jobs.json',jobs)
if __name__=='__main__':main()
