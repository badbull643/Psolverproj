"""Validate arbitrary split proofs without rerunning search."""
from verify import row,sat,verify
def need(q):
 if not q:raise ValueError('Invalid certificate')
def check(t,r):
 v=verify(t,r['draft']);need(v['feasible'] and v['rows_ok'])
 lower=v['bound']
 def close(tree,s,k):
  if set(tree)=={'odd'}:
   used=set();pay=s.count('1');masks=tree['odd'];need(type(masks)==list)
   for mask in masks:
    need(type(mask)==str and len(mask)==5 and set(mask)<={'0','1'})
    I,b=row(t,mask)
    b^=sum(int(s[i]) for i in I if i<len(s))%2
    J={i for i in I if i>=len(s)}
    need(b==1 and not J&used)
    if not J:
     need(len(masks)==1);return
    used.update(J);pay+=1
   need(pay>k);return
  need(set(tree)=={'0','1'} and len(s)<8)
  for b in '01':close(tree[b],s+b,k)
 for tree in r['trees']:
  close(tree,'',lower);lower+=1
 x=r['witness']
 need(type(x)==str and len(x)==8 and set(x)<={'0','1'} and sat(t,x))
 need(lower==r['lower'] and lower<=x.count('1')==r['upper']<=v['weight'])
 need(r['complete']==(lower==x.count('1')))
 return lower,x.count('1')
