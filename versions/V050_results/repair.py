"""Post-hoc test. Receives only original equations, a verified bound and draft."""
from time import perf_counter_ns
def repair(t,target,draft):
 n=0;cuts=0
 start=perf_counter_ns()
 rows=[]
 for q in range(1,32):
  mask=0
  for j,x in enumerate(t['A']):
   if q>>j&1:mask^=x
  rows.append((mask,(q&t['b']).bit_count()%2))
 def walk(s,x,spent):
  nonlocal n,cuts
  n+=1;free=255^(2**len(s)-1)
  odd=sorted({mask&free for mask,b in rows if (x&mask).bit_count()%2!=b},key=lambda a:(a.bit_count(),a))
  if 0 in odd:cuts+=1;return None
  used=0;need=0
  for a in odd:
   if not a&used:used|=a;need+=1
  if spent+need>target:cuts+=1;return None
  if len(s)==8:return s
  preferred=int(draft[len(s)])
  for d in (preferred,1-preferred):
   out=walk(s+str(d),x|(d<<len(s)),spent+d)
   if out is not None:return out
  return None
 out=walk('',0,0)
 return out,n,cuts,perf_counter_ns()-start
