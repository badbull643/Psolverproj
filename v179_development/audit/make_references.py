"""Post-input-freeze independent value references; never used inside solver."""
import itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
refs={
 '01':lambda x:max(0,x),'02':lambda x:min(0,x),
 '03':lambda x,y:x != y,'04':lambda x,y:(x+y,x-y),
 '05':lambda x,y:max(0,x-y),'06':lambda x:(max(0,x),min(0,x)),
 '08':abs,'09':lambda x,y:(x>=0)==(y>=0),
 '10':lambda p:tuple(reversed(p)) if p[0]<0 else tuple(p),
 '11':lambda a,b,c:sum((a,b,c))%2==1,
 '12':lambda p:(p[0]+p[1],p[0]-p[1]),'13':lambda x,y:x*y,
 '17':lambda p,z:p[0]+p[1]>z,'18':lambda x,y:abs(x)+abs(y),
 '19':lambda a,b,c,d:a+b==c+d}
result={}
for i,fn in refs.items():
    t=json.loads((ROOT/'cases'/(i+'.json')).read_text())
    result[i]=[fn(*row) for row in itertools.product(*(x['values'] for x in t['inputs']))]
(ROOT/'references.json').write_text(json.dumps(result,indent=1)+'\n')
