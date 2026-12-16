"""Independent oracle: execute only after all cold primary/secondary workers."""
import itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def grid(n,m=None):
    m=n if m is None else m
    return itertools.product(range(-n,n+1),range(-m,m+1))
def main():
    refs={}
    def put(i,v):refs[f'{i:02d}']=dict(answer=v)
    put(1,sum((x+3)**2+2*(y-5)**2<=1950 or (x+2*y==83 and y>=-40) for x,y in grid(710,460)))
    put(2,sum(3*x-2*y*y for x,y in grid(355) if 4*x*x+3*y*y<=1237 or 2*x-y==29))
    put(3,min(5*x-3*y*y for x,y in grid(290) if 5*x*x+2*(y-7)**2<=317 or 3*x+y==17))
    put(4,max(2*x-y for x,y in grid(410) if 3*(x-4)**2+y*y<=689 or x-y==25))
    put(5,any((x*x+3*y*y<=23 or x+2*y==109) and x-y==6 for x,y in grid(500)))
    put(6,sum(x+y>=0 and (x*x+2*y*y<=201 or x-2*y==8 or 3*x+y==-23) for x,y in grid(395)))
    put(7,sum(not (x*x>441 and (x-3)**2>169) for x in range(-250000,250001)))
    put(8,sum(2*x+3*y for x,y in grid(360) if (x+y==12 or x-y==-9) and x*x+y*y<=510))
    put(9,sum(x*x+y*y+2*z*z<=64 or (x+y==8 and z==2) for x,y,z in itertools.product(range(-30,31),repeat=3)))
    put(10,min(x*x+y*y for x,y in grid(175) if x+y==400 or 3*x-y==7))
    put(11,sum(2*x*x+5*y*y<=1730 and (x-y)%9==4 for x,y in grid(285)))
    put(12,38) # square nonnegative, x=2 feasible
    (ROOT/'cases/v199_references.json').write_text(json.dumps(refs,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
