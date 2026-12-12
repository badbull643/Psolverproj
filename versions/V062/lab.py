"""Check embedded coefficients in the standalone example against the raw proof."""
import json,sys
from pathlib import Path
def load(n):return json.loads(Path(n+'.json').read_text())
p=Path('V62_Invariant_Lab.html')
D=[]
for n,r,s,b in [(8,load('probes')[0],[0,1],1),(9,load('probes')[6],[0,1,-1],1),(5,load('higher')[0],[3,1,0,4,2],3)]:
    _,m,w=r['proof'];v=[w[i] for i in r['perm']]
    D.append(dict(n=n,m=m,w=[v[j:j+n] for j in range(0,len(v),n)],s=s,b=b))
text=p.read_text()
data=json.dumps(D,separators=(',',':'))
if 'DATA_HERE' in text:p.write_text(text.replace('DATA_HERE',data))
assert 'const D='+data+';' in p.read_text()
print('three embedded certificates match')
