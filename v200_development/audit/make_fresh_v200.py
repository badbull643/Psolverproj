"""Same-author literal cases authored after local source freeze."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Count labeled permutations of 0 through 9 whose successive entries, including the closing pair, differ in absolute value by at least 3, and whose first entry is even.",dict(L=0,H=9,A=8,S=1,D=3,P=2,Z=0),"count(q,permutations(integers(L,H)),forall(i,integers(L,A),abs(q[i]-q[i+S])>=D) and abs(q[H]-q[L])>=D and q[L]%P==Z)"),
("Count permutations of 0 through 10 with successive absolute differences at least 3, first entry at most 4 and last entry at least 7.",dict(L=0,H=10,A=9,S=1,D=3,F=4,E=7),"count(q,permutations(integers(L,H)),forall(i,integers(L,A),abs(q[i]-q[i+S])>=D) and q[L]<=F and q[H]>=E)"),
("Count permutations of 0 through 10 with entries four positions apart differing by at least 3, and entries at indices 3 and 7 summing to at most 8 (indices start at 0).",dict(L=0,H=10,A=6,S=4,D=3,I=3,J=7,K=8),"count(q,permutations(integers(L,H)),forall(i,integers(L,A),abs(q[i]-q[i+S])>=D) and q[I]+q[J]<=K)"),
("Count permutations of 0 through 9 whose first value is at most 5; for adjacent positions i and i+1, if i is even their values differ by at least 3, otherwise they sum to at most 12 (indices start at 0).",dict(L=0,H=9,A=8,S=1,D=3,P=2,Z=0,F=5,K=12),"count(q,permutations(integers(L,H)),q[L]<=F and forall(i,integers(L,A),(i%P==Z and abs(q[i]-q[i+S])>=D) or (i%P!=Z and q[i]+q[i+S]<=K)))"),
("Find the largest subset of 0 through 41 having no distinct pair with absolute difference 4, 9 or 13.",dict(L=0,H=41,A=4,B=9,C=13),"maximum(q,subsets(integers(L,H)),card(q),forall(x,q,forall(y,q,x==y or (abs(x-y)!=A and abs(x-y)!=B and abs(x-y)!=C))))"),
("Find the largest subset of 0 through 49 having no distinct pair with absolute difference 5, 8 or 14.",dict(L=0,H=49,A=5,B=8,C=14),"maximum(q,subsets(integers(L,H)),card(q),forall(x,q,forall(y,q,x==y or (abs(x-y)!=A and abs(x-y)!=B and abs(x-y)!=C))))"),
("Maximize the sum of 1+(x modulo 5) over subsets of 0 through 34 in which no distinct pair has absolute difference 2, 7 or 12.",dict(L=0,H=34,S=1,M=5,A=2,B=7,C=12),"maximum(q,subsets(integers(L,H)),total(x,q,S+x%M,True),forall(x,q,forall(y,q,x==y or (abs(x-y)!=A and abs(x-y)!=B and abs(x-y)!=C))))"),
("Find the largest subset of 0 through 34 such that no distinct pair differs by 5 or sums to 17 or 37.",dict(L=0,H=34,A=5,B=17,C=37),"maximum(q,subsets(integers(L,H)),card(q),forall(x,q,forall(y,q,x==y or (abs(x-y)!=A and x+y!=B and x+y!=C))))"),
("Count sequences of length 16 from 1 through 4 with unequal entries one or four positions apart, first entry 1 and last entry not 1.",dict(L=1,H=4,N=16,Z=0,A=14,B=11,S=1,D=4,E=15),"count(q,sequences(integers(L,H),N),forall(i,integers(Z,A),q[i]!=q[i+S]) and forall(i,integers(Z,B),q[i]!=q[i+D]) and q[Z]==L and q[E]!=L)"),
("Maximize the sum of a sequence of length 16 with entries from 1 through 4; adjacent entries differ, and entries three positions apart sum to at most 5.",dict(L=1,H=4,N=16,Z=0,A=14,B=12,S=1,D=3,K=5,E=15),"maximum(q,sequences(integers(L,H),N),total(i,integers(Z,E),q[i],True),forall(i,integers(Z,A),q[i]!=q[i+S]) and forall(i,integers(Z,B),q[i]+q[i+D]<=K))"),
("Sum the entry sums of all sequences of length 12 with entries from -1 through 2, entries three positions apart unequal, and first plus last at most 1.",dict(L=-1,H=2,N=12,Z=0,B=8,D=3,K=1,E=11),"total(q,sequences(integers(L,H),N),total(i,integers(Z,E),q[i],True),forall(i,integers(Z,B),q[i]!=q[i+D]) and q[Z]+q[E]<=K)"),
("Does a sequence of length 15 from 0 through 1 exist with every adjacent pair distinct including the closing pair?",dict(L=0,H=1,N=15,A=13,E=14,S=1),"exists(q,sequences(integers(L,H),N),forall(i,integers(L,A),q[i]!=q[i+S]) and q[E]!=q[L])"),
("Count integer triples in [0,30]^3 with x+y at most 12 or y+z=23.",dict(L=0,H=30,A=12,B=23,I=0,J=1,K=2),"count(q,tuples(integers(L,H),integers(L,H),integers(L,H)),q[I]+q[J]<=A or q[J]+q[K]==B)"),
("Maximize 27-2(x+3)^2 over real x between -8 and 6.",dict(L=-8,H=6,K=27,A=2,B=3,P=2),"maximum(x,reals(L,H),K-A*(x+B)**P,True)"),
("Count sequences of length 8 with values from 1 through 4, whose entry sum is 18, with first entry not equal to last.",dict(L=1,H=4,N=8,Z=0,E=7,K=18),"count(q,sequences(integers(L,H),N),total(i,integers(Z,E),q[i],True)==K and q[Z]!=q[E])"),
("Count pairs of integers from -100 through 100 with 3x^2+2y^2<=653 and x+y divisible by 7.",dict(H=100,A=3,B=2,K=653,P=2,M=7,Z=0,I=0,J=1),"count(q,tuples(integers(-H,H),integers(-H,H)),A*q[I]**P+B*q[J]**P<=K and (q[I]+q[J])%M==Z)")
]
def main():
    p=ROOT/'cases/v200_fresh';p.mkdir()
    jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        name=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term));dest=p/(name+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v200_fresh',id=name,cap=300000,input=str(dest.relative_to(ROOT)),statement=statement,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v200_jobs.json',jobs)
if __name__=='__main__':main()
