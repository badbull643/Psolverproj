"""Independent arithmetic/identity references; no solver imports.
Same-author targeted exact examples, execute only after workers finish."""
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
    a['01']=check(11-(x+y-3)**4-(x-y+1)**2,(1,2),(x+y-3)**4+(x-y+1)**2)
    a['02']=check(5+(x+2*y-z-3)**4+(x-y+1)**2+(z-2)**2,(1,2,2),(x+2*y-z-3)**4+(x-y+1)**2+(z-2)**2,True)
    a['03']=check(7-(x-y)**6-(x+y-2)**2,(1,1),(x-y)**6+(x+y-2)**2)
    a['04']=check(12-(x+y+z-4)**4-(x-y)**2-(z-2)**2,(1,1,2),(x+y+z-4)**4+(x-y)**2+(z-2)**2)
    g=x*x+y*y-2;h=x-1
    a['05']=check(4*x+2*y-(x+y-2)**4,(1,1),-g-2*h+(x-1)**2+(y-1)**2+(x+y-2)**4,guards=(g,h))
    g=x+y+(x+y-3)**4+(x-y+1)**2-3
    a['06']=check(x+y,(1,2),-g+(x+y-3)**4+(x-y+1)**2,guards=(g,))
    a['07']=check(2+(x*x+y*y-5)**2+(x-y+1)**2,(1,2),(x*x+y*y-5)**2+(x-y+1)**2,True)
    # AM-GM: nonnegative A=x^4*y^2, B=x^2*y^4, C=1.
    # A+B+C >= 3*(ABC)^(1/3)=3*x²*y², equality x=y=1.
    mot=x**4*y**2+x**2*y**4+1-3*x**2*y**2
    assert mot.subs({x:1,y:1})==0
    a['08']=0
    a['09']=sum(i+j==5 or i-j==4 for i in range(-12,13) for j in range(-12,13))
    a['10']=sum(2*i*i+j for i in range(1,15) for j in range(-4,7))
    # Cauchy Schwarz and x=y=sqrt(5/2).
    a['11']='sqrt(10)'
    a['12']=check(8+3*(x-2)**2,(2,),3*(x-2)**2,True)
    (ROOT/'cases/v203_references.json').write_text(json.dumps({k:dict(answer=v) for k,v in a.items()},indent=2)+'\n')
if __name__=='__main__':main()
