"""Independent affine constraint formulation and structural certificate audit.
Post-primary audit, not a frozen primary comparator.
"""
import json,time,math,functools,operator,collections
from pathlib import Path
P=json.loads(Path('protocol.json').read_text()); R=json.loads(Path('walsh_results.json').read_text());C={(r['n'],r['family']):r for r in json.loads(Path('walsh_certificates.json').read_text())}
def xor(xs):return functools.reduce(operator.xor,xs,0)
def support(op,s,n):
 if 'filter' in op:return {s,s^(2**op['filter'])}
 return {xor(op['rows'][j] for j in range(n) if s//2**j%2)}
def m(c,s):return sum(math.prod(w[0]+(-1 if s&2**i else 1)*w[1] for i,w in enumerate(row)) for row in c['mixtures'])
def check(c,r):
 cert=C.get((c['n'],c['family']));edgechecks=0
 if cert:
  S=[set(x) for x in cert['spaces']];seen=set()
  for p,s,parent in cert['parents']:
   assert (p,s) not in seen and s in S[p]
   if parent is None:assert s in c['queries']
   else:
    b,u,i=parent;assert (b,u) in seen and [p,i,b] in c['edges'];assert s in support(c['ops'][i],u,c['n'])
   seen.add((p,s))
  assert seen=={(p,s) for p,Z in enumerate(S) for s in Z}
  for a,i,b in c['edges']:
   for s in S[b]:assert support(c['ops'][i],s,c['n'])<=S[a];edgechecks+=1
  assert all(set(c['queries'])<=Z for Z in S)
 return edgechecks
def reference(c):
 n=c['n'];cache={};out=[];ranks=[];times=[];work=[];maxbits=0
 for word in c['words']:
  t=time.perf_counter_ns();rows=[2**j for j in range(n)];b=[0]*n;eq={};consistent=True;visits=0
  for i in word:
   op=c['ops'][i]
   if 'filter' in op:
    j=op['filter'];a,d=rows[j],b[j]
    while a:
     k=a.bit_length()-1
     if k not in eq:eq[k]=(a,d);break
     q,z=eq[k];a^=q;d^=z;visits+=1
    if not a and d:consistent=False;break
   else:
    selected=[[j for j in range(n) if mask&2**j] for mask in op['rows']];visits+=n*n
    rows,b=[xor(rows[j] for j in ids) for ids in selected],[(sum(b[j] for j in ids)+(op['bias']>>k&1))%2 for k,ids in enumerate(selected)]
  ranks.append(len(eq));ans=[]
  if consistent:
   chars=[(0,1)]
   for a,d in eq.values():chars += [(u^a,k*(-1 if d else 1)) for u,k in chars]
   for s in [0,rows[0]]:
    z=0
    for u,k in chars:
     v=u^s
     if v not in cache:cache[v]=m(c,v)
     z+=k*cache[v];visits+=1
    assert z%len(chars)==0;ans.append(z//len(chars));maxbits=max(maxbits,abs(z).bit_length())
   if b[0]:ans[1]*=-1
  else:ans=[0,0]
  out.append(ans);times.append(time.perf_counter_ns()-t);work.append(visits)
 return out,dict(eval_ns=times,logical_visits=work,max_rank=max(ranks),cache_size=len(cache),max_numerator_bits=maxbits)
if __name__=='__main__':
 audit=[]
 for c,r in zip(P['cases'],R):
  assert (c['n'],c['family'])==(r['n'],r['family']);t=time.perf_counter_ns();checks=check(c,r);cert_ns=time.perf_counter_ns()-t
  out,stats=reference(c);assert out==r['direct_outputs'];assert 'compiled_outputs' not in r or out==r['compiled_outputs'];assert 'dense_outputs' not in r or out==r['dense_outputs'];audit.append(dict(n=c['n'],family=c['family'],checks=checks,certificate_ns=cert_ns,reference=stats,outputs=out))
 Path('audit_results.json').write_text(json.dumps(audit,indent=2));print('all 480 independent affine-constraint output pairs match; certificate edge checks',sum(a['checks'] for a in audit),'dense reference pairs',sum(len(r.get('dense_outputs',[])) for r in R))
