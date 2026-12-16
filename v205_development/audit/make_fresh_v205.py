"""Targeted same-author literals after source/acquisition freeze."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Maximize 19-(3x+y-8)^4-(x-y)^2 on [-6,6]^2.",dict(L=-6,H=6,I=0,J=1,A=19,B=3,C=8,P=4,Q=2),"maximum(q,tuples(reals(L,H),reals(L,H)),A-(B*q[I]+q[J]-C)**P-(q[I]-q[J])**Q,True)"),
("Minimize 7+(x+2y+z-7)^6+(x-y)^2+(z-1)^2 on [-5,5]^3.",dict(L=-5,H=5,I=0,J=1,K=2,A=7,B=2,C=1,P=6),"minimum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A+(q[I]+B*q[J]+q[K]-A)**P+(q[I]-q[J])**B+(q[K]-C)**B,True)"),
("Maximize 7x+3y-(x+y-2)^4 where x²+y²≤2, x≤1, x,y∈[-4,4].",dict(L=-4,H=4,I=0,J=1,A=7,B=3,C=2,D=1,P=4),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J]-(q[I]+q[J]-C)**P,q[I]**C+q[J]**C<=C and q[I]<=D)"),
("Maximize x+3y under x+3y+(x-y+2)^4+(x+y-4)^2≤10 on [-6,6]^2.",dict(L=-6,H=6,I=0,J=1,A=10,B=3,C=2,P=4),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+B*q[J],q[I]+B*q[J]+(q[I]-q[J]+C)**P+(q[I]+q[J]-P)**C<=A)"),
("Minimize 6+(x²+y²-25)^2+(x-y+1)^2 in [0,6]^2.",dict(L=0,H=6,I=0,J=1,A=6,B=2,C=25,D=1),"minimum(q,tuples(reals(L,H),reals(L,H)),A+(q[I]**B+q[J]**B-C)**B+(q[I]-q[J]+D)**B,True)"),
("Minimize 3+(x-y)^8+(x+y-4)^2 over [-6,6]^2.",dict(L=-6,H=6,I=0,J=1,A=3,P=8,B=2,C=4),"minimum(q,tuples(reals(L,H),reals(L,H)),A+(q[I]-q[J])**P+(q[I]+q[J]-C)**B,True)"),
("Minimize x^4 y²+x² y^4+729-27x² y² in [0,5]^2.",dict(L=0,H=5,I=0,J=1,P=4,Q=2,C=729,A=27),"minimum(q,tuples(reals(L,H),reals(L,H)),q[I]**P*q[J]**Q+q[I]**Q*q[J]**P+C-A*q[I]**Q*q[J]**Q,True)"),
("Maximize x+y over x²+y²≤7 on [-4,4]^2.",dict(L=-4,H=4,I=0,J=1,P=2,C=7),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+q[J],q[I]**P+q[J]**P<=C)"),
("Count integer pairs in [-9,9]^2 with x+3y=6 or x-y=2.",dict(L=-9,H=9,I=0,J=1,B=3,A=6,C=2),"count(q,tuples(integers(L,H),integers(L,H)),q[I]+B*q[J]==A or q[I]-q[J]==C)"),
("Sum 4i²+3j for -2≤i≤12 and 1≤j≤9.",dict(L=-2,H=12,A=1,B=9,P=2,C=4,D=3),"total(i,integers(L,H),total(j,integers(A,B),C*i**P+D*j,True),True)"),
("Does an integer -15≤i≤15 satisfy i²=121?",dict(L=-15,H=15,P=2,A=121),"exists(i,integers(L,H),i**P==A)"),
("Minimize 11+5(x-4)^2 on [-8,9].",dict(L=-8,H=9,A=11,B=5,C=4,P=2),"minimum(x,reals(L,H),A+B*(x-C)**P,True)"),
]
def main():
    p=ROOT/'cases/v205_fresh';p.mkdir();jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        key=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term));dest=p/(key+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v205_fresh',id=key,input=str(dest.relative_to(ROOT)),statement=statement,cap=300000,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v205_jobs.json',jobs)
if __name__=='__main__':main()
