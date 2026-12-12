"""All choices are between digit IDs 15,16. No oracle or solver imports."""
import math
from math49 import span,support,statement,check,formula,subset
ARMS='FABHCD'
SCALE=1.5
def require(x,msg):
 if not x:raise ValueError(msg)
def bits(x,n):return ''.join(str(x>>j&1) for j in range(n))
def number(s):return int(s[::-1],2) if s else 0
def pack(xs):
 used=score=0
 for a in sorted(set(xs),key=lambda x:(x.bit_count(),x)):
  if a and not used&a:used|=a;score+=1
 return score
def prompt(t,arm):
 require(arm in list(ARMS),'Unknown arm')
 q=statement(t)
 if arm in 'BHCD':
  rows=support(t,'structural');check(t,'structural',rows)
  q+='\nPossible deductions. Brackets list the original equation numbers added modulo two.\n'+'\n'.join('['+subset(p)+'] '+formula(x,y) for x,y,p in rows)
 if arm!='F':
  q+='\nFirst draft an eight-digit assignment x1 to x8 in order, with as few ones as possible. Then write five 5-bit masks. Each mask selects original equations E1 through E5 from left to right. For example 10100 adds E1 and E3. Aim for odd right sides on mutually disjoint variable sets, one set per assigned one. Pad unused masks with 00000. Then write a standalone proof. Check the draft against the originals and correct mistakes. You may use a different proof.'
 q+='\nBe concise. Verify the assignment and explain why fewer ones cannot work. Do not refer to the draft or notes in the final proof.'
 return '<|im_start|>system\nYou are a mathematical problem solver. Give a self-contained proof.<|im_end|>\n<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n'+('Assignment: ' if arm!='F' else '')
def separator(j):
 return ('\nMask '+str(1+(j-8)//5)+': ') if j in (8,13,18,23,28) else ''
END='\nFinal standalone proof:\n'
class Controller:
 def __init__(self,t,arm):
  self.arm=arm;self.t=t
  self.rows=span(t) if arm in 'HCD' else []
  self.odd={p:a for a,b,p in self.rows if b}
 def options(self,s):
  """Return two (exclusion reason or None, logit delta) pairs."""
  if self.arm in 'AB':return [(None,0),(None,0)]
  if len(s)<8:
   out=[]
   for d in (0,1):
    v=number(s+str(d));free=255^(2**(len(s)+1)-1)
    need=[(x&free,p) for x,y,p in self.rows if (v&x).bit_count()%2!=y]
    bad=next((p for m,p in need if not m),None)
    reason='contradiction '+bits(bad,5) if bad else None
    cost=d if self.arm=='C' else d+pack(m for m,p in need) if self.arm=='D' else 0
    out.append((reason,-SCALE*cost))
   return out
  done,partial=divmod(len(s)-8,5)
  used=0
  for i in range(done):
   row=number(s[8+5*i:13+5*i])
   used|=self.odd.get(row,0)
  candidates={p:a for p,a in self.odd.items() if not a&used}
  # Normal form. Continue until maximal, then pad. No claim of maximum.
  if not candidates:candidates={0:0}
  prefix=s[8+done*5:]
  out=[]
  for d in '01':
   fits=[m for p,m in candidates.items() if bits(p,5).startswith(prefix+d)]
   if not fits:out.append(('no legal row extension',0));continue
   if self.arm=='C':benefit=-min(m.bit_count() for m in fits)
   elif self.arm=='D':benefit=max(min(4-done,pack(a for a in candidates.values() if not a&m)) for m in fits)
   else:benefit=0
   out.append((None,SCALE*benefit))
  return out
 def decide(self,s,raw):
  require(len(s)<33 and len(raw)==2 and all(math.isfinite(v) for v in raw),'bad decision')
  opts=self.options(s)
  scores=[None if why else raw[j]+delta for j,(why,delta) in enumerate(opts)]
  legal=[j for j in range(2) if scores[j] is not None]
  require(legal,'empty mask')
  chosen=max(legal,key=lambda j:scores[j])
  return dict(prefix=s,raw=list(raw),excluded=[o[0] for o in opts],scores=scores,chosen=chosen,
              forced=len(legal)==1,override=chosen!=int(raw[1]>raw[0]))
def replay(t,arm,trace):
 if arm=='F':require(trace==[],'unexpected digit trace');return ''
 ctrl=Controller(t,arm);s=''
 require(len(trace)==33,'missing digit')
 for item in trace:
  require(ctrl.decide(s,item['raw'])==item,'controller mismatch')
  s+=str(item['chosen'])
 return s
