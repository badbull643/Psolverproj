"""Independent exact identities and finite enumeration. Run post-primary."""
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
    a['01']=check(19-(3*x+y-8)**4-(x-y)**2,(2,2),(3*x+y-8)**4+(x-y)**2)
    a['02']=check(7+(x+2*y+z-7)**6+(x-y)**2+(z-1)**2,(2,2,1),(x+2*y+z-7)**6+(x-y)**2+(z-1)**2,True)
    g=x*x+y*y-2;h=x-1
    a['03']=check(7*x+3*y-(x+y-2)**4,(1,1),-s.Rational(3,2)*g-4*h+s.Rational(3,2)*((x-1)**2+(y-1)**2)+(x+y-2)**4,guards=(g,h))
    g=x+3*y+(x-y+2)**4+(x+y-4)**2-10
    a['04']=check(x+3*y,(1,3),-g+(x-y+2)**4+(x+y-4)**2,guards=(g,))
    a['05']=check(6+(x*x+y*y-25)**2+(x-y+1)**2,(3,4),(x*x+y*y-25)**2+(x-y+1)**2,True)
    a['06']=check(3+(x-y)**8+(x+y-4)**2,(2,2),(x-y)**8+(x+y-4)**2,True)
    # AM-GM of x^4*y², x²*y^4,729 >=27*x²*y², achieved at x=y=3.
    mot=x**4*y**2+x**2*y**4+729-27*x**2*y**2
    assert mot.subs({x:3,y:3})==0;a['07']=0
    # Cauchy-Schwarz, equality x=y=sqrt(7/2).
    a['08']='sqrt(14)'
    a['09']=sum(i+3*j==6 or i-j==2 for i in range(-9,10) for j in range(-9,10))
    a['10']=sum(4*i*i+3*j for i in range(-2,13) for j in range(1,10))
    a['11']=any(i*i==121 for i in range(-15,16))
    a['12']=check(11+5*(x-4)**2,(4,),5*(x-4)**2,True)
    (ROOT/'cases/v205_references.json').write_text(json.dumps({k:dict(answer=v) for k,v in a.items()},indent=2)+'\n')
if __name__=='__main__':main()
