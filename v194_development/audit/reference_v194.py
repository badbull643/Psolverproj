"""Independent plain Python direct grid/reference. Run only after primary."""
import itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def grid(n):return itertools.product(range(-n,n+1),repeat=2)
def main():
    refs={}
    def put(i,v):refs[f'{i:02d}']=dict(answer=v)
    put(1,sum(2*x**4+5*y*y==3202 and x-y<=7 for x,y in grid(400)))
    put(2,sum(3*x*x-4*x*y+5*y*y<=113 and x+y>2 for x,y in grid(300)))
    put(3,sum(x*x+2*y*y<197 and x%4==1 for x,y in grid(350)))
    put(4,sum(x*x-2*y for x,y in grid(250) if 4*x*x+9*y*y<=441 and x>=-3))
    put(5,sum(x*x+2*y*y+3*z*z==142 and x+y+z>=0 for x,y,z in itertools.product(range(-40,41),repeat=3)))
    put(6,any(x*x+5*y*y==-3 for x,y in grid(600)))
    put(7,sum(2*x-3*y==16 and y*y<=77 for x,y in grid(500)))
    put(8,sum(x**3+2*y*y<=-418 and x>=-15 and y>=-12 for x,y in grid(500)))
    put(9,sum((x-4)**2+2*(y+3)**2<=93 and x+y>=-2 for x,y in grid(250)))
    put(10,max(3*x-2*y for x,y in grid(200) if x*x+4*y*y<=222))
    put(11,sum(x**4-3*x*x<1800 and x%5!=2 for x in range(-5000,5001)))
    put(12,sum(x*x+y*y<=64 or x+y==11 for x,y in grid(180)))
    put(13,sum(t[0]<t[-1] for t in itertools.permutations(range(1,6))))
    put(14,all(x*x>=0 for x in range(-23,24)))
    put(15,sum(i*j for i in range(1,25) for j in range(1,25) if i%2==0 and j%3==2))
    put(16,max(7*x-3*x*x for x in range(-31,32)))
    (ROOT/'cases/v194_references.json').write_text(json.dumps(refs,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
