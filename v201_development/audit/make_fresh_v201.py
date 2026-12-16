"""Post-source-freeze same-author literal inputs. No reference values in cases."""
from pathlib import Path
from psolve import mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
rows=[
("Count permutations of 0 through 10 with successive entries including closing pair differing by at least 3, first entry at most 5 and last entry odd.",dict(L=0,H=10,A=9,S=1,D=3,F=5,P=2,O=1),"count(q,permutations(integers(L,H)),forall(i,integers(L,A),abs(q[i]-q[i+S])>=D) and abs(q[H]-q[L])>=D and q[L]<=F and q[H]%P==O)"),
("Over permutations of 0 through 8 whose entries two positions apart never sum to 7, sum the score twice the first minus three times the fifth plus the last.",dict(L=0,H=8,A=6,D=2,K=7,I=0,J=4,M=8,B=2,C=3),"total(q,permutations(integers(L,H)),B*q[I]-C*q[J]+q[M],forall(i,integers(L,A),q[i]+q[i+D]!=K))"),
("Maximize the sum of 1 plus residue modulo 4 over subsets of 0 through 37 having no distinct pair differing by 4, 7 or 11.",dict(L=0,H=37,S=1,M=4,A=4,B=7,C=11),"maximum(q,subsets(integers(L,H)),total(x,q,S+x%M,True),forall(x,q,forall(y,q,x==y or (abs(x-y)!=A and abs(x-y)!=B and abs(x-y)!=C))))"),
("Minimize the sum of (position modulo 3 minus 1) times entry over length-14 sequences of 0 through 3 whose adjacent entries are different and entries three apart sum to at least 2.",dict(L=0,H=3,N=14,Z=0,E=13,A=12,B=10,S=1,D=3,K=2,M=3),"minimum(q,sequences(integers(L,H),N),total(i,integers(Z,E),(i%M-S)*q[i],True),forall(i,integers(Z,A),q[i]!=q[i+S]) and forall(i,integers(Z,B),q[i]+q[i+D]>=K))"),
("Count permutations of 0 through 10 with each entry at indices 0 through 5 less than the entry five positions later, and first entry odd.",dict(L=0,H=10,A=5,D=5,P=2,O=1),"count(q,permutations(integers(L,H)),forall(i,integers(L,A),q[i]<q[i+D]) and q[L]%P==O)"),
("Does a length-17 sequence of 0 or 1 exist with successive entries unequal including the last and first?",dict(L=0,H=1,N=17,Z=0,A=15,E=16,S=1),"exists(q,sequences(integers(L,H),N),forall(i,integers(Z,A),q[i]!=q[i+S]) and q[E]!=q[Z])"),
("Sum the sums of entries over length-13 sequences of -2 through 1 with entries four positions apart unequal and first plus last at most -1.",dict(L=-2,H=1,N=13,Z=0,E=12,A=8,D=4,K=-1),"total(q,sequences(integers(L,H),N),total(i,integers(Z,E),q[i],True),forall(i,integers(Z,A),q[i]!=q[i+D]) and q[Z]+q[E]<=K)"),
("Maximize the sum of 2 plus residue modulo 5 over subsets of 0 through 39 such that no distinct pair differs by 6 or sums to 23 or 41.",dict(L=0,H=39,S=2,M=5,A=6,B=23,C=41),"maximum(q,subsets(integers(L,H)),total(x,q,S+x%M,True),forall(x,q,forall(y,q,x==y or (abs(x-y)!=A and x+y!=B and x+y!=C))))"),
("Maximize 12x+10y+28z for x,y,z in [-7,7], x²+y²+z²≤9 and 2(x-1)²+(y+1)²+3z²≤18.",dict(L=-7,H=7,I=0,J=1,K=2,A=12,B=10,C=28,P=2,D=9,U=2,V=1,W=3,R=18),"maximum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A*q[I]+B*q[J]+C*q[K],q[I]**P+q[J]**P+q[K]**P<=D and U*(q[I]-V)**P+(q[J]+V)**P+W*q[K]**P<=R)"),
("Minimize -10x+2y-12z-12u over [-6,6]^4, x²+y²+z²+u²≤7 and 3x²+(y+2)²+2(z-1)²+4u²≤10.",dict(L=-6,H=6,I=0,J=1,K=2,M=3,A=10,B=2,C=12,P=2,D=7,U=3,V=1,W=4,R=10),"minimum(q,tuples(reals(L,H),reals(L,H),reals(L,H),reals(L,H)),-A*q[I]+B*q[J]-C*q[K]-C*q[M],q[I]**P+q[J]**P+q[K]**P+q[M]**P<=D and U*q[I]**P+(q[J]+B)**P+B*(q[K]-V)**P+W*q[M]**P<=R)"),
("Maximize 8x-8y on [-5,5]^2, x²+y²≤5 and 2(x-1)²+3y²≤5.",dict(L=-5,H=5,I=0,J=1,A=8,P=2,C=5,U=2,V=1,W=3),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]-A*q[J],q[I]**P+q[J]**P<=C and U*(q[I]-V)**P+W*q[J]**P<=C)"),
("Maximize 12x+16y-12z on [-6,6]^3, x²+y²+z²≤6, 2x²+(y-1)²+3z²≤6, and (x+y)²+(z-1)²+y²≤17.",dict(L=-6,H=6,I=0,J=1,K=2,A=12,B=16,P=2,C=6,U=2,V=1,W=3,R=17),"maximum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A*q[I]+B*q[J]-A*q[K],q[I]**P+q[J]**P+q[K]**P<=C and U*q[I]**P+(q[J]-V)**P+W*q[K]**P<=C and (q[I]+q[J])**P+(q[K]-V)**P+q[J]**P<=R)"),
("Maximize 10x+12y+5z-5u over [-6,6]^4, x²+y²+z²+u²≤7, 2x²+y²+3(z-1)²+2(u+1)²≤6, and z-u≤2.",dict(L=-6,H=6,I=0,J=1,K=2,M=3,A=10,B=12,C=5,P=2,D=7,U=2,V=1,W=3,R=6),"maximum(q,tuples(reals(L,H),reals(L,H),reals(L,H),reals(L,H)),A*q[I]+B*q[J]+C*q[K]-C*q[M],q[I]**P+q[J]**P+q[K]**P+q[M]**P<=D and U*q[I]**P+q[J]**P+W*(q[K]-V)**P+U*(q[M]+V)**P<=R and q[K]-q[M]<=U)"),
("Maximize 4x+48y on [-4,4]^2, 4x²+4y²≤10 and 4(x-1)²+8y²≤19.",dict(L=-4,H=4,I=0,J=1,A=4,B=48,P=2,C=10,V=1,W=8,R=19),"maximum(q,tuples(reals(L,H),reals(L,H)),A*q[I]+B*q[J],A*q[I]**P+A*q[J]**P<=C and A*(q[I]-V)**P+W*q[J]**P<=R)"),
("Maximize x+y+z on [-5,5]^3, x²+y²+z²≤2 and x²+2y²+3z²≤100.",dict(L=-5,H=5,I=0,J=1,K=2,P=2,C=2,W=3,R=100),"maximum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),q[I]+q[J]+q[K],q[I]**P+q[J]**P+q[K]**P<=C and q[I]**P+C*q[J]**P+W*q[K]**P<=R)"),
("Maximize 5x+7y+4z on [-5,5]^3, x²+y²+z²≤6, 2x²+y²+z²≤50, x≤1 and y≤1.",dict(L=-5,H=5,I=0,J=1,K=2,A=5,B=7,C=4,P=2,D=6,U=2,R=50,V=1),"maximum(q,tuples(reals(L,H),reals(L,H),reals(L,H)),A*q[I]+B*q[J]+C*q[K],q[I]**P+q[J]**P+q[K]**P<=D and U*q[I]**P+q[J]**P+q[K]**P<=R and q[I]<=V and q[J]<=V)"),
("Count integer triples from -20 through 20 with x+y=7 or x²+z²≤25.",dict(L=-20,H=20,I=0,J=1,K=2,A=7,B=25,P=2),"count(q,tuples(integers(L,H),integers(L,H),integers(L,H)),q[I]+q[J]==A or q[I]**P+q[K]**P<=B)"),
("Sum i²+j³ over i from 1 through 120 and j from -9 through 27.",dict(L=1,H=120,A=-9,B=27,P=2,Q=3),"total(i,integers(L,H),total(j,integers(A,B),i**P+j**Q,True),True)"),
("Maximize 31-3(x-2)² over real x from -8 through 9.",dict(L=-8,H=9,A=31,B=3,C=2,P=2),"maximum(x,reals(L,H),A-B*(x-C)**P,True)"),
("Count length-9 sequences from 0 through 3 with entry sum 14 and first entry unequal to last.",dict(L=0,H=3,N=9,Z=0,E=8,K=14),"count(q,sequences(integers(L,H),N),total(i,integers(Z,E),q[i],True)==K and q[Z]!=q[E])"),
]
def main():
    p=ROOT/'cases/v201_fresh';p.mkdir()
    jobs=[]
    for i,(statement,params,term) in enumerate(rows,1):
        key=f'{i:02d}';d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=params,term=term));dest=p/(key+'.json');E.dump(dest,d)
        jobs.append(dict(cohort='v201_fresh',id=key,input=str(dest.relative_to(ROOT)),statement=statement,cap=300000,expected=None,training_overlap=False))
    E.dump(ROOT/'cases/v201_jobs.json',jobs)
if __name__=='__main__':main()
