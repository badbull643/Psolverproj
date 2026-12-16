"""Independent finite enumeration and simple real inequality, post-primary only."""
import itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def grid(n,m=None):return itertools.product(range(-n,n+1),range(-(n if m is None else m),(n if m is None else m)+1))
def main():
    refs={}
    def put(i,v):refs[f'{i:02d}']=dict(answer=v)
    put(1,sum(3*(x-6)**2+2*(y+4)**2<=16801 and x*y%13==0 and (x+2*y)%11==3 for x,y in grid(660,420)))
    put(2,sum(5*x*x+7*y*y<=21509 and (x-3*y)%17==4 for x,y in grid(510,390)))
    put(3,sum(x*x+2*y for x,y in grid(335) if x**4+3*y*y<=24577 and (x+y)%7==0))
    put(4,min(2*x*x-5*y for x,y in grid(390) if 4*x*x+3*(y-7)**2<=691 and x+y>=8))
    put(5,sum(3*x*x+y*y+4*z*z<=98 and (x-2*y+z)%7==1 for x,y,z in itertools.product(range(-48,49),range(-24,25),range(-32,33))))
    put(6,sum(x*y<=183 and (x+y)%9==2 for x,y in itertools.product(range(1,131),repeat=2)))
    put(7,sum(3*x*x+2*y*y<=157 or x+4*y==37 for x,y in grid(305)))
    put(8,sum(s[0]>s[4] and s[1]+s[5]<=8 for s in itertools.permutations(range(1,9))))
    put(9,sum(sum(s)==44 for s in itertools.combinations(range(2,19),5)))
    put(10,sum(i*i*j for i in range(2,32) for j in range(1,20) if i%4==2 and j%2==1))
    put(11,sum(s[0]==s[3] and s[4]>s[1] for s in itertools.product(range(1,6),repeat=5)))
    # Squared term nonnegative; equality at feasible x=-4.
    put(12,21)
    (ROOT/'cases/v197_references.json').write_text(json.dumps(refs,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
