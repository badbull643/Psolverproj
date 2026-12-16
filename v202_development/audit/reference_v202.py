"""Independent exact reference calculation, no solver imports. Run only
after all cold workers complete. Same-author targeted identities."""
import json
from pathlib import Path
import sympy as s
ROOT=Path(__file__).resolve().parents[1]
x,y,z=s.symbols('x y z')
def check(f,w,gs,identity,minimum=False):
    sub=dict(zip((x,y,z),w));v=f.subs(sub)
    assert not v.free_symbols
    for op,g in gs:
        q=g.subs(sub)
        assert q<=0 if op=='le' else q==0
    assert all(-8<=p<=9 for p in w)
    target=f-v if minimum else v-f
    assert s.expand(target-identity)==0
    return int(v)
def main():
    a={}
    g1=x*x+y*y-2;g2=2*x*x+y*y-3
    a['01']=check(6*x+4*y-(x-y)**2,(1,1),[('le',g1),('le',g2)],-g1-g2+3*(x-1)**2+2*(y-1)**2+(x-y)**2)
    g1=x*x+y*y+z*z-6;g2=2*x*x+y*y+(z-1)**2-4
    a['02']=check(-6*x-4*y-6*z+(x-y)**2,(1,1,2),[('le',g1),('le',g2)],-g1-g2+3*(x-1)**2+2*(y-1)**2+2*(z-2)**2+(x-y)**2,True)
    g=x+y+(x-1)**4+(y-2)**2-3
    a['03']=check(x+y,(1,2),[('le',g)],-g+(x-1)**4+(y-2)**2)
    a['04']=check(x**4,(2,),[('le',x**4-16)],16-x**4)
    a['05']=check(9-((x-1)**2+(y+1)**2)**2,(1,-1),[],((x-1)**2+(y+1)**2)**2)
    g=x+y-3;a['06']=check(x+y-(x-1)**2,(1,2),[('eq',g)],-g+(x-1)**2)
    a['07']=check(3*(x-2)**4+2*(y+1)**2-5,(2,-1),[],3*(x-2)**4+2*(y+1)**2,True)
    g=x*x+y*y-2;h=x-1;a['08']=check(4*x+2*y-(x-y)**4,(1,1),[('le',g),('le',h)],-g-2*h+(x-1)**2+(y-1)**2+(x-y)**4)
    a['09']=sum(i+j==4 or i-j==3 for i in range(-10,11) for j in range(-10,11))
    a['10']=sum(i*i-j for i in range(1,13) for j in range(-3,9))
    # Cauchy Schwarz: (x+y)^2<=2(x²+y²)<=6, equality at x=y=sqrt(3/2)
    a['11']='sqrt(6)'
    a['12']=check(7+2*(x-3)**2,(3,),[],2*(x-3)**2,True)
    (ROOT/'cases/v202_references.json').write_text(json.dumps({k:dict(answer=v) for k,v in a.items()},indent=2)+'\n')
if __name__=='__main__':main()
