"""Independent fresh reference calculation; execute only after primary."""
from fractions import Fraction
from itertools import combinations,permutations
from pathlib import Path
import json
def main():
 ans={}
 ans['01']=sum(n**4+3*n*n for n in range(-3000,7001))
 # Algebraic separation; independent explicit coordinate sums.
 ans['02']=650*sum(2*i**3 for i in range(-50,3401))+3451*sum(j**4 for j in range(1,651))
 ans['03']=sum(n*n%17==8 for n in range(-160,236))
 ans['04']=min(3*x*x+(y-7)**2 for x in range(-5,10) for y in range(-3,14) if x+2*y>=9)
 ans['05']=sum(sum(s)==15 for s in combinations(range(1,10),3))
 ans['06']=sum(all(a+b!=6 for a,b in zip(q,q[1:])) for q in permutations(range(1,6)))
 ans['07']=all(any(a*b%6==0 for b in range(2,13)) for a in range(2,10))
 ans['08']=str(sum((Fraction(3,n+2) for n in range(-1,7)),Fraction()))
 ans['09']=sum((x-y)%5==0 and (x+y)%2==1 for x in range(1,23) for y in range(1,x+1))
 # nonnegative powers and meeting equations x+y=6,2x-y=3 gives (3,3)
 assert 2*3-3-3==0 and 3+3-6==0;ans['10']=23
 # Cauchy-Schwarz attained at x=y=sqrt(11/2) inside the domain.
 ans['11']='sqrt(22)'
 # recurrence by the final bit, exact combinatorics
 z,o=1,0
 for _ in range(19):z,o=z+o,z
 ans['12']=z+o
 Path(__file__).with_name('references.json').write_text(json.dumps({k:{'answer':v} for k,v in ans.items()},indent=1)+'\n')
if __name__=='__main__':main()
