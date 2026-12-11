"""V4: certified unary facts and equality propagation. Standard library only."""
import math,heapq,itertools

def parity(x):return x.bit_count()%2

def local_coarse(s):
 if s['kind']=='add':return {'kind':'gcd','g':math.gcd(*s['moves'])}
 mask=next((m for m in range(1,32) if all(not parity(m&a) for a in s['moves'])),0)
 return {'kind':'parity','mask':mask}

def local_exact(s):
 g=s['moves']
 if s['kind']=='xor':
  # List one word of original move indices per span element. Only 32 states.
  words={0:[]}
  for i,a in enumerate(g):
   for x,w in list(words.items()):words.setdefault(x^a,w+[i])
  return {'kind':'xor-span','words':{str(x):w for x,w in sorted(words.items())}}
 a=min(g);D=[None]*a;D[0]=0;pred=[None]*a;H=[(0,0)]
 while H:
  d,r=heapq.heappop(H)
  if D[r]!=d:continue
  for i,v in enumerate(g):
   q=(r+v)%a;z=d+v
   if D[q] is None or z<D[q]:D[q]=z;pred[q]=[r,i];heapq.heappush(H,(z,q))
 return {'kind':'residue','D':D,'pred':pred}

def check_fact(s,c):
 """Checks certificates by arithmetic and closure, not discovery routine."""
 try:
  g=s['moves'];k=c['kind']
  if k=='gcd':return s['kind']=='add' and type(c['g']) is int and c['g']>0 and all(a%c['g']==0 for a in g)
  if k=='parity':return s['kind']=='xor' and type(c['mask']) is int and 0<=c['mask']<32 and all(parity(c['mask']&a)==0 for a in g)
  if k=='xor-span':
   if s['kind']!='xor':return False
   W=c['words'];X={int(x) for x in W}
   if not 0 in X or len(X)!=len(W) or any(str(int(x))!=x or not 0<=int(x)<32 for x in W):return False
   for x,w in W.items():
    z=0
    for i in w:
     if type(i) is not int or not 0<=i<len(g):return False
     z^=g[i]
    if z!=int(x):return False
   return all((x^a) in X for x in X for a in g)
  if k!='residue' or s['kind']!='add':return False
  a=min(g);D=c['D'];P=c['pred']
  if len(D)!=a or len(P)!=a or D[0]!=0 or P[0] is not None:return False
  for r,d in enumerate(D):
   if d is None:
    if P[r] is not None:return False
    continue
   if type(d) is not int or d<0 or d%a!=r:return False
   if r:
    q,i=P[r]
    if type(q) is not int or type(i) is not int or not 0<=q<a or not 0<=i<len(g) or D[q] is None or D[q]+g[i]!=d:return False
   for v in g:
    e=D[(r+v)%a]
    if e is None or e>d+v:return False
  return True
 except (KeyError,ValueError,TypeError,IndexError,AttributeError):return False

def accepts(s,c,v):
 d=v-s['start'];k=c['kind']
 if k=='gcd':return d>=0 and d%c['g']==0
 if k=='parity':return not parity((v^s['start'])&c['mask'])
 if k=='xor-span':return str(v^s['start']) in c['words']
 D=c['D'];z=D[d%len(D)];return d>=0 and z is not None and d>=z

def construct(s,c,v):
 assert accepts(s,c,v)
 if c['kind']=='xor-span':return {'value':v,'word':c['words'][str(v^s['start'])]}
 g=s['moves'];d=v-s['start'];a=len(c['D']);r=d%a;z=c['D'][r];counts=[0]*len(g)
 while r:
  r,i=c['pred'][r];counts[i]+=1
 counts[g.index(a)]+=(d-z)//a
 return {'value':v,'counts':counts}

def verify_witness(t,w):
 try:
  if len(w)!=3:return False
  for s,p in zip(t['stations'],w):
   v=p['value'];g=s['moves']
   if type(v) is not int or not s['lo']<=v<=s['hi']:return False
   if s['kind']=='add':
    c=p['counts']
    if len(c)!=len(g) or any(type(x) is not int or x<0 for x in c) or s['start']+sum(x*y for x,y in zip(c,g))!=v:return False
   else:
    x=s['start']
    for i in p['word']:
     if type(i) is not int or not 0<=i<len(g):return False
     x^=g[i]
    if x!=v:return False
  return all(w[j]['value']==w[i]['value']+d for i,j,d in t['links'])
 except (KeyError,TypeError,IndexError):return False

def direct(t):
 """Independent solver: concrete DP/BFS, then enumerate compatible values."""
 dom=[];work=0
 for s in t['stations']:
  g=s['moves'];a=s['start'];reach={a}
  if s['kind']=='add':
   for x in range(a,s['hi']+1):
    work+=1
    if x in reach:
     for y in g:
      work+=1
      if x+y<=s['hi']:reach.add(x+y)
  else:
   todo=[a]
   while todo:
    x=todo.pop()
    for y in g:
     work+=1;z=x^y
     if z not in reach:reach.add(z);todo.append(z)
  dom.append(sorted(v for v in reach if s['lo']<=v<=s['hi']))
 # Links fixed chain 0->1->2; deliberately stronger global reference.
 d,e=(l[2] for l in t['links']);solutions=[]
 for x in dom[0]:
  work+=1
  if x+d in dom[1] and x+d+e in dom[2]:solutions.append([x,x+d,x+d+e])
 return {'solutions':solutions,'local_domains':dom,'work':work}

class State:
 def __init__(self,t):
  self.t=t;self.dom=[set(range(s['lo'],s['hi']+1)) for s in t['stations']];self.coarse=[None]*3;self.exact=[None]*3;self.events=[]
 def eligible(self):
  # Dominance exclusions, NOT claims that all completions of a textual prefix fail.
  out={}
  for i in range(3):
   if self.exact[i] is not None:out[i]='subsumed by exact fact';out[i+3]='exact fact already retained'
   elif self.coarse[i] is not None:out[i]='coarse fact already retained'
  for a,(i,j,d) in enumerate(self.t['links'],6):
   if {x+d for x in self.dom[i]}==self.dom[j]:out[a]='link already consistent'
  return [a for a in range(8) if a not in out],out
 def heuristic(self,a):
  # No hidden solution data. Link gain computed from current retained domains.
  if a<3:
   s=self.t['stations'][a];return 0.4+(math.log2(math.gcd(*s['moves'])) if s['kind']=='add' else 0.6)
  if a<6:return 1.4+0.15*math.log2(1+len(self.dom[a-3]))
  i,j,d=self.t['links'][a-6];n=len(self.dom[i])+len(self.dom[j]);z=len({x+d for x in self.dom[i]}&self.dom[j]);return 2+2*(n-2*z)/max(1,n)
 def snapshot(self):return [sorted(x) for x in self.dom]
 def step(self,a):
  before=self.snapshot();eligible,excluded=self.eligible();cert=None
  if a not in eligible:receipt='no-op: '+excluded[a]
  elif a<6:
   i=a%3;s=self.t['stations'][i];cert=local_coarse(s) if a<3 else local_exact(s)
   if not check_fact(s,cert):raise RuntimeError('local certificate rejected')
   if a<3:self.coarse[i]=cert
   else:self.exact[i]=cert
   self.dom[i]={v for v in self.dom[i] if accepts(s,cert,v)}
   receipt=f'{chr(65+i)} {cert["kind"]}'
  else:
   i,j,d=self.t['links'][a-6];z=self.dom[i]&{y-d for y in self.dom[j]};self.dom[i]=z;self.dom[j]={x+d for x in z};receipt=f'link {chr(65+i)}{chr(65+j)}'
  after=self.snapshot();event=dict(action=a,before=before,after=after,certificate=cert,receipt=receipt,excluded=excluded.get(a),gain=sum(map(len,before))-sum(map(len,after)))
  self.events.append(event);return event
 def verdict(self):
  if any(not d for d in self.dom):return {'status':'impossible','empty':next(i for i,d in enumerate(self.dom) if not d)}
  if all(c is not None for c in self.exact) and all({x+d for x in self.dom[i]}==self.dom[j] for i,j,d in self.t['links']):
   x=min(self.dom[0]);d,e=(l[2] for l in self.t['links']);w=[construct(s,c,v) for s,c,v in zip(self.t['stations'],self.exact,[x,x+d,x+d+e])]
   if not verify_witness(self.t,w):raise RuntimeError('witness rejected')
   return {'status':'possible','witness':w}
  return {'status':'unknown'}

def replay(t,events,verdict):
 """Separate proof checker: no call to State.step or synthesis. Recompute each inference."""
 try:
  D=[set(range(s['lo'],s['hi']+1)) for s in t['stations']];exact=set();coarse=set()
  for e in events:
   a=e['action'];c=e['certificate']
   if type(a) is not int or not 0<=a<8 or e['before']!=[sorted(d) for d in D]:return False
   if c is not None:
    if a>=6:return False
    i=a%3;s=t['stations'][i]
    if not check_fact(s,c) or (a<3)!=(c['kind'] in ('gcd','parity')) or i in exact or (a<3 and i in coarse):return False
    (coarse if a<3 else exact).add(i);D[i]={v for v in D[i] if accepts(s,c,v)}
   elif a>=6:
    i,j,d=t['links'][a-6];left=D[i].copy();right=D[j].copy()
    D[i]={v for v in left if v+d in right};D[j]={v for v in right if v-d in left}
   elif not (a%3 in exact or (a<3 and a in coarse)):return False
   if e['after']!=[sorted(d) for d in D] or e['gain']!=sum(map(len,e['before']))-sum(map(len,e['after'])):return False
  if verdict['status']=='impossible':return type(verdict['empty']) is int and 0<=verdict['empty']<3 and not D[verdict['empty']]
  if verdict['status']=='possible':return verify_witness(t,verdict['witness'])
  return verdict['status']=='unknown'
 except (KeyError,TypeError,ValueError,IndexError):return False
