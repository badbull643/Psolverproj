"""Independent direct grids/enumeration and one finite frontier DP; post-primary."""
import itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def grid(n):return itertools.product(range(-n,n+1),repeat=2)
def weight_subset():
    # Previous five decisions, exact include/exclude path DP, independent
    # of Psolver. Last bit is most recently chosen integer.
    dp={0:0}
    for i in range(1,77):
        new={}
        for mask,value in dp.items():
            for take in (0,1):
                if take and (mask & ((1<<1)|(1<<4))):continue
                nxt=((mask<<1)|take)&31
                new[nxt]=max(new.get(nxt,-1),value+take*(1+i%4))
        dp=new
    return max(dp.values())
def main():
    refs={}
    def put(i,v):refs[f'{i:02d}']=dict(answer=v)
    put(1,sum(3*x*x+5*y*y<=14801 and x*y%17==0 and (x-y)%9==2 for x,y in grid(440)))
    put(2,sum(2*x*x+3*y*y==5003 and 2*x+y<31 for x in range(-900,901) for y in range(-160,161)))
    put(3,sum((x-3)**4+5*(y+4)**2<=8023 and x+y>=-11 for x,y in grid(360)))
    put(4,sum(3*x*x-y for x,y in grid(380) if 2*x*x+y*y<1024 and (x+y)%5==1))
    put(5,max(4*x-3*y*y for x,y in grid(480) if x*x+3*y*y<=493 and x-y<=11))
    put(6,sum(x*x+8*x*y+17*y*y<=85 and (x+y)%3==0 for x,y in grid(550)))
    put(7,sum(x*x+2*y*y+5*z*z<=84 and (x+y-z)%5==2 for x,y,z in itertools.product(range(-31,32),repeat=3)))
    put(8,sum(x*x+y*y<=121 or 2*x-y==9 for x,y in grid(310)))
    put(9,sum(x+y<=57 and (x-y)%7==2 for x,y in itertools.product(range(1,51),repeat=2)))
    put(10,sum(t[1]>t[0] and t[-1]<t[2] for t in itertools.permutations(range(1,8))))
    put(11,sum(sum(t)==39 for t in itertools.combinations(range(1,18),4)))
    put(12,weight_subset())
    put(13,sum(i*j*j for i in range(1,22) for j in range(1,24) if i%2==1 and j%3==0))
    put(14,sum(t[0]!=t[-1] and t[1]+t[2]==4 for t in itertools.product(range(4),repeat=6)))
    put(15,sum(x**6 for x in range(1,241)))
    # 17 - (x-3)^2 <= 17, equality at feasible x=3.
    put(16,17)
    (ROOT/'cases/v196_references.json').write_text(json.dumps(refs,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
