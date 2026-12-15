"""Independent direct Python computations; run only after primary."""
import itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def grid(n):return itertools.product(range(-n,n+1),repeat=2)
def main():
    refs={}
    def put(i,v):refs[f'{i:02d}']=dict(answer=v)
    put(1,sum(2*x*x+7*y*y<=19845 and x*y%11==0 and (x+y)%7==3 for x,y in grid(430)))
    put(2,sum(x*x+4*y*y==2704 and 3*x-2*y>=-19 for x in range(-800,801) for y in range(-120,121)))
    put(3,sum(x*x+2*y*y for x,y in grid(310) if x*x+3*y*y<=786 and (x-y)%6==1))
    put(4,min(5*x+2*y*y for x,y in grid(350) if x*x+2*y*y<=361 and x+y>=-5))
    put(5,sum(2*x*x+3*y*y+z*z<=63 and (x+y+z)%4==0 for x,y,z in itertools.product(range(-32,33),repeat=3)))
    put(6,sum((x+5)**4+2*(y-7)**2<=5200 and x-y<9 for x,y in grid(480)))
    put(7,any(x*x+2*y*y==607 and (x+y)%9==4 for x,y in grid(900)))
    put(8,sum(x*x+10*x*y+26*y*y<=100 and x+y>=0 for x,y in grid(500)))
    put(9,sum(x*x+y*y<=100 or x-y==13 for x,y in grid(250)))
    put(10,sum(x**3-2*x for x in range(-9000,9001) if x*x<=12345 and x%7==2))
    put(11,sum(x*y==84 and x*x+y*y<4000 for x,y in grid(85)))
    put(12,sum(x*x+y*y<=121 and x*y%3!=0 for x,y in grid(120)))
    put(13,sum(t[0]>t[1] and t[0]>t[-1] for t in itertools.permutations(range(1,7))))
    put(14,sum(i*i+i*j for i in range(1,18) for j in range(1,20) if j%2==0))
    put(15,all(x*x+2*x+1>=0 for x in range(-41,47)))
    put(16,sum(x**5 for x in range(1,401)))
    (ROOT/'cases/v195_references.json').write_text(json.dumps(refs,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
