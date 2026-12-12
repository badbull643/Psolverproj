"""Public task generation, certificate construction and independent checking."""
from random import Random
from itertools import combinations
import hashlib,json
N=8
def sha(data):return hashlib.sha256(data).hexdigest()
def canon(t):return json.dumps(t,sort_keys=True,separators=(',',':')).encode()
def tasks():
 r=Random(490071)
 for i in range(6):
  A=[];span={0}
  while len(A)<5:
   m=r.randrange(1,256)
   if m in span:continue
   span|={x^m for x in span};A.append(m)
  yield dict(id='P'+str(i+1),A=A,b=r.randrange(1,32))
def positions(m):return [j for j in range(m.bit_length()) if m>>j&1]
def subset(m):return ','.join(str(i+1) for i in positions(m))
def formula(a,b):return ' + '.join('x'+str(i+1) for i in positions(a))+' = '+str(b)
def statement(t):
 return 'Let x1 through x8 be bits. All five equations below are modulo 2. Find the minimum number of ones among the eight bits. Give a rigorous proof, including an attaining assignment and a lower bound.\n'+'\n'.join('E%d: %s'%(i+1,formula(a,t['b']>>i&1)) for i,a in enumerate(t['A']))
def span(t):
 d=[(0,0,0)]
 for i,a in enumerate(t['A']):
  d+=[(x^a,y^(t['b']>>i&1),p|1<<i) for x,y,p in d]
 return d[1:]
def support(t,arm):
 if arm=='minimal':return []
 rows=span(t);chosen=[]
 if arm=='conventional':
  # Unique reduced basis: eliminate each pivot from all other rows.
  for i in range(N):
   choices=[q for q in rows if q[0]>>i&1]
   if not choices:continue
   a,b,p=min(choices)
   chosen=[(x^a,y^b,z^p) if x>>i&1 else (x,y,z) for x,y,z in chosen]
   chosen.append((a,b,p));rows=[q for q in rows if not q[0]>>i&1]
 elif arm=='structural':
  # A disjoint odd support forces a separate one. Then fill spare slots.
  used=0
  rows.sort(key=lambda q:(q[0].bit_count(),-q[1],q[0]))
  for q in rows:
   if q[1] and not q[0]&used:
    chosen.append(q);used|=q[0]
    if len(chosen)==5:break
  chosen.extend([q for q in rows if q not in chosen][:5-len(chosen)])
 else:raise ValueError(arm)
 return chosen
def check(t,arm,rows):
 if len(rows)!=(0 if arm=='minimal' else 5):raise ValueError("count")
 for a,b,p in rows:
  if not 0<p<32 or not 0<a<256 or b not in (0,1):raise ValueError("invalid consequence")
  for j in range(9):
   v=sum(((t['A'][i]>>j)&1 if j<8 else (t['b']>>i)&1) for i in positions(p))%2
   if v!=((a>>j)&1 if j<8 else b):raise ValueError("invalid provenance")
def prompt(t,arm):
 rows=support(t,arm);check(t,arm,rows)
 q=statement(t)
 if rows:
  q+='\nUse any suitable method. Check feasibility, rule out smaller values and justify every deduction from the original equations. Computed consequences follow. Each prefix lists original equation numbers added modulo 2.\n'
  q+='\n'.join('['+subset(p)+'] '+formula(x,y) for x,y,p in rows)
 return '<|im_start|>system\nYou are a mathematical problem solver. Give a self-contained proof.<|im_end|>\n<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n'
def schedule():
 rows=[]
 for t in tasks():
  for arm in ('minimal','conventional','structural'):
   s=prompt(t,arm);rows.append(dict(task=t['id'],arm=arm,sha=sha(s.encode())))
 Random(49271).shuffle(rows)
 return rows
