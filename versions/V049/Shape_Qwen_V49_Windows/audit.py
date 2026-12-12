from math49 import *
from time import perf_counter_ns
from pathlib import Path
def solutions(t):
 return [x for x in range(256) if all(sum(x>>i&1 for i in positions(a))%2==(t['b']>>j&1) for j,a in enumerate(t['A']))]
def audit():
 for t in tasks():
  S=solutions(t);assert len(S)==8
  best=min(x.bit_count() for x in S)
  print(t['id'],best,'witness',subset(min(S,key=int.bit_count)))
  for arm in ['minimal','conventional','structural']:
   start=perf_counter_ns();rows=support(t,arm);end=perf_counter_ns();check(t,arm,rows);stop=perf_counter_ns()
   assert all((x&a).bit_count()%2==b for x in S for a,b,p in rows)
   if rows:
    count=sum(all((x&a).bit_count()%2==b for a,b,p in rows) for x in range(256))
    if arm=='conventional':assert count==8
    odd=[a for a,b,p in rows if b]
    pack=max(len(q) for k in range(6) for q in combinations(odd,k) if all(not a&b for a,b in combinations(q,2)))
    assert pack<=best
    print(arm,'pack',pack,'remaining',count,'build/check ns',end-start,stop-end)
    a,b,p=rows[0]
    try:check(t,arm,[(a,1-b,p)]+rows[1:])
    except ValueError:pass
    else:raise AssertionError("tampering accepted")
 assert len(schedule())==18
if __name__=='__main__':audit()
