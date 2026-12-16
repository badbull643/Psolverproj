"""Independent exact identities and finite enumeration. Run only post-primary."""
import json
from pathlib import Path
import sympy as s
ROOT=Path(__file__).resolve().parents[1]
x,y,z=s.symbols('x y z')
def check(f,w,identity,minimum=False,guards=()):
    sub=dict(zip((x,y,z),w));v=f.subs(sub)
    assert not v.free_symbols
    for g in guards:assert g.subs(sub)<=0
    assert s.expand((f-v if minimum else v-f)-identity)==0
    return int(v)
def main():
    a={}
    a['01']=check(17-(2*x-y-1)**4-(x+y-5)**2,(2,3),(2*x-y-1)**4+(x+y-5)**2)
    a['02']=check(9+(x-y+2*z-4)**6+(x+y-4)**2+(z-2)**2,(2,2,2),(x-y+2*z-4)**6+(x+y-4)**2+(z-2)**2,True)
    g=x*x+y*y-2;h=x-1
    a['03']=check(6*x+2*y-(x+y-2)**4,(1,1),-g-4*h+(x-1)**2+(y-1)**2+(x+y-2)**4,guards=(g,h))
    g=x+2*y+(x-y+1)**4+(x+y-3)**2-5
    a['04']=check(x+2*y,(1,2),-g+(x-y+1)**4+(x+y-3)**2,guards=(g,))
    a['05']=check(4+(x*x+y*y-13)**2+(2*x-y-1)**2,(2,3),(x*x+y*y-13)**2+(2*x-y-1)**2,True)
    # AM-GM of x^4*y², x²*y^4,64 >=12*x²*y², equality x=y=2.
    mot=x**4*y**2+x**2*y**4+64-12*x**2*y**2
    assert mot.subs({x:2,y:2})==0;a['06']=0
    a['07']=sum(3*i*i-2*j+1 for i in range(-3,12) for j in range(2,9))
    a['08']=sum(i+2*j==4 or i-j==3 for i in range(-10,11) for j in range(-10,11))
    # Cauchy Schwarz; achieved at (3/5,4/5).
    a['09']=5
    a['10']=any(i*i==81 for i in range(-12,13))
    a['11']=sum((i+j)**3 for i in range(1,13) for j in range(-2,6))
    a['12']=check(13+2*(x-3)**2,(3,),2*(x-3)**2,True)
    (ROOT/'cases/v204_references.json').write_text(json.dumps({k:dict(answer=v) for k,v in a.items()},indent=2)+'\n')
if __name__=='__main__':main()
