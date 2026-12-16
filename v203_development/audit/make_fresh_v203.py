"""Post-source-freeze targeted same-author literal cases; no answer/witness."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Maximize 11-(x+y-3)^4-(x-y+1)^2 over [-5,5]^2.",dict(L=-5,H=5,I=0,J=1,A=11,B=3,P=4,Q=2,C=1),"maximum(q,tuples(reals(L,H),reals(L,H)),A-(q[I]+q[J]-B)**P-(q[I]-q[J]+C)**Q,True)"),
("Minimize 5+(x+2y-z-3)^4+(x-y+1)^2+(z-2)^2 over [-5,5]^3.",dict(L=-5,H=5,I=0,J=1,K=2,A=5,B=2,C=3,D=1,P=4),"minimum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A+(q[I]+B*q[J]-q[K]-C)**P+(q[I]-q[J]+D)**B+(q[K]-B)**B,True)"),
("Maximize 7-(x-y)^6-(x+y-2)^2 over [-4,4]^2.",dict(L=-4,H=4,I=0,J=1,A=7,P=6,B=2),"maximum(q,tuples(reals(L,H),reals(L,H)),A-(q[I]-q[J])**P-(q[I]+q[J]-B)**B,True)"),
("Maximize 12-(x+y+z-4)^4-(x-y)^2-(z-2)^2 over [-5,5]^3.",dict(L=-5,H=5,I=0,J=1,K=2,A=12,P=4,B=2),"maximum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A-(q[I]+q[J]+q[K]-P)**P-(q[I]-q[J])**B-(q[K]-B)**B,True)"),
("Maximize 4x+2y-(x+y-2)^4 over [-4,4]^2 with x²+y²≤2 and x≤1.",dict(L=-4,H=4,I=0,J=1,A=4,B=2,C=1),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J]-(q[I]+q[J]-B)**A,q[I]**B+q[J]**B<=B and q[I]<=C)"),
("Maximize x+y over [-4,4]^2 with x+y+(x+y-3)^4+(x-y+1)^2≤3.",dict(L=-4,H=4,I=0,J=1,A=3,P=4,B=2,C=1),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+q[J],q[I]+q[J]+(q[I]+q[J]-A)**P+(q[I]-q[J]+C)**B<=A)"),
("Minimize 2+(x²+y²-5)^2+(x-y+1)^2 over [0,4]^2.",dict(L=0,H=4,I=0,J=1,A=2,B=5,C=1),"minimum(q,tuples(reals(L,H),reals(L,H)),A+(q[I]**A+q[J]**A-B)**A+(q[I]-q[J]+C)**A,True)"),
("Minimize x^4 y²+x² y^4+1-3x² y² over [0,3]^2.",dict(L=0,H=3,I=0,J=1,P=4,Q=2,C=1,A=3),"minimum(q,tuples(reals(L,H),reals(L,H)),q[I]**P*q[J]**Q+q[I]**Q*q[J]**P+C-A*q[I]**Q*q[J]**Q,True)"),
("Count integer pairs in [-12,12]^2 with x+y=5 or x-y=4.",dict(L=-12,H=12,I=0,J=1,A=5,B=4),"count(q,tuples(integers(L,H),integers(L,H)),q[I]+q[J]==A or q[I]-q[J]==B)"),
("Sum 2i²+j for integer 1≤i≤14 and -4≤j≤6.",dict(L=1,H=14,A=-4,B=6,P=2),"total(i,integers(L,H),total(j,integers(A,B),P*i**P+j,True),True)"),
("Maximize x+y over [-6,6]^2 with x²+y²≤5.",dict(L=-6,H=6,I=0,J=1,P=2,C=5),"maximum(q,tuples(reals(L,H),reals(L,H)),q[I]+q[J],q[I]**P+q[J]**P<=C)"),
("Minimize 8+3(x-2)^2 over [-6,7].",dict(L=-6,H=7,A=8,B=3,C=2,P=2),"minimum(x,reals(L,H),A+B*(x-C)**P,True)"),
]
def main():
    p=ROOT/'cases/v203_fresh';p.mkdir();jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        key=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term));dest=p/(key+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v203_fresh',id=key,input=str(dest.relative_to(ROOT)),statement=statement,cap=300000,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v203_jobs.json',jobs)
if __name__=='__main__':main()
