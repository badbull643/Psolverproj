"""Independent arithmetic reference. Run only after all primary runs."""
import json,math
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def moment(a,b,k):return sum(i**k for i in range(a,b+1))
def count(a,b):return b-a+1
def mixedpower(a,b,c,d,k):return sum(math.comb(k,h)*moment(a,b,h)*moment(c,d,k-h) for h in range(k+1))
out=[
sum(9*k**4-7*k**2+11 for k in range(17,1000017)),
sum(7*k**3-2*k for k in range(-123456,654322)),
sum(k**7+3*k**5-5*k**2 for k in range(201,200201)),
F(moment(-17003,23001,9),7)-2*moment(-17003,23001,4)+13*count(-17003,23001),
mixedpower(-4001,19000,21,20020,4)+2*moment(-4001,19000,1)*moment(21,20020,1),
moment(1,10000,3)*moment(-6000,7000,2)+5*moment(1,10000,1)*moment(-6000,7000,1)-3*count(1,10000)*moment(-6000,7000,4),
moment(1,800000,3)-2*moment(-1000,40000,2),
0,0,
sum(i*i for i in range(-250,901) if i%13==4),
sum(i*i+9*i==36 for i in range(-10000,10001)),
sum(math.comb(3,p)*math.comb(3-p,q)*moment(1,101,p)*moment(-100,200,q)*moment(3,1003,3-p-q) for p in range(4) for q in range(4-p))
]
p=ROOT/'cases/references.json';d=json.loads(p.read_text())
d['v192_fresh']={f'{i:02}':{'answer':int(x) if isinstance(x,F) and x.denominator==1 else str(x) if isinstance(x,F) else x,'method':'independent arithmetic'} for i,x in enumerate(out,1)}
p.write_text(json.dumps(d,indent=1,sort_keys=True)+'\n')
