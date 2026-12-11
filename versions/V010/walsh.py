import json,time,collections,math,itertools,sys
from pathlib import Path
P=json.loads(Path('protocol.json').read_text())
def ns():return time.perf_counter_ns()
def pull(op,s):
 if 'filter' in op:return ((s,1),(s^(1<<op['filter']),1)) # divided by 2
 z=0;u=s
 while u:
  b=u&-u;z^=op['rows'][b.bit_length()-1];u^=b
 return ((z,-1 if (s&op['bias']).bit_count()%2 else 1),)
def moment(c,s):
 return sum(math.prod(a-b if s>>i&1 else a+b for i,(a,b) in enumerate(m)) for m in c['mixtures'])
def closure(c):
 t=ns(); S=[set(c['queries']) for _ in range(c['phases'])];q=collections.deque((p,s) for p in range(len(S)) for s in sorted(S[p]));parents={ (p,s):None for p,s in q}; checks=terms=0
 inc=[[e for e in c['edges'] if e[2]==p] for p in range(len(S))]
 while q:
  p,s=q.popleft()
  for a,i,b in inc[p]:
   checks+=1
   for u,k in pull(c['ops'][i],s):
    terms+=1
    if u not in S[a]:
     if len(parents)>=P['coordinate_cap']:return None,dict(status='cap',widths=list(map(len,S)),checks=checks,terms=terms,compile_ns=ns()-t)
     S[a].add(u);parents[a,u]=(p,s,i);q.append((a,u))
 # explicit sparse certificate of all updates
 rules={ (a,i,b):[(s,pull(c['ops'][i],s)) for s in sorted(S[b])] for a,i,b in c['edges']}
 return (S,rules,parents),dict(status='closed',widths=list(map(len,S)),checks=checks,terms=terms,rule_terms=sum(len(z) for rr in rules.values() for _,z in rr),compile_ns=ns()-t)
def run_compiled(c,comp):
 S,rules,parents=comp;t=ns();init={s:moment(c,s) for s in sorted(S[0])};init_ns=ns()-t; out=[];times=[];work=[];total=0
 for w in c['words']:
  t=ns();p=0;v=init;steps=0
  for i in w:
   b=next(b for a,j,b in c['edges'] if a==p and j==i);d=2 if 'filter' in c['ops'][i] else 1;new={}
   for s,expr in rules[p,i,b]:
    z=sum(k*v[u] for u,k in expr);assert z%d==0;new[s]=z//d;steps+=len(expr)
   p=b;v=new
  out.append([v[s] for s in c['queries']]);times.append(ns()-t);work.append(steps)
 return out,dict(init_ns=init_ns,init_coordinate_factors=len(init)*c['n']*len(c['mixtures']),eval_ns=times,eval_terms=work,max_output_bits=max(abs(z).bit_length() for a in out for z in a))
def direct(c):
 # exact reverse sparse pullback; shared moment cache across all words and queries
 cache={};out=[];times=[];work=[];maxbits=0
 for w in c['words']:
  t=ns();nwork=0;ans=[];capped=False
  for s in c['queries']:
   v={s:1};den=1
   for i in reversed(w):
    op=c['ops'][i];new=collections.defaultdict(int)
    if 'filter' in op:den*=2
    for u,k in v.items():
     for j,a in pull(op,u):new[j]+=a*k;nwork+=1
    if nwork>P['direct_term_visit_cap_per_word']:capped=True;break
    v={j:a for j,a in new.items() if a}
   if capped:break
   z=0
   for j,a in v.items():
    if j not in cache:cache[j]=moment(c,j)
    z+=a*cache[j]
   assert z%den==0;ans.append(z//den);maxbits=max(maxbits,abs(z).bit_length(),den.bit_length(),*(abs(a).bit_length() for a in v.values()))
  out.append(None if capped else ans);times.append(ns()-t);work.append(nwork)
 return out,dict(eval_ns=times,eval_terms=work,cache_size=len(cache),init_coordinate_factors=len(cache)*c['n']*len(c['mixtures']),max_reported_integer_bits=maxbits)
def dense(c):
 t=ns();n=c['n'];N=1<<n
 init=[sum(math.prod(m[i][x>>i&1] for i in range(n)) for m in c['mixtures']) for x in range(N)]; it=ns()-t
 # independent direct point transport, no Walsh computations
 tables=[]
 for op in c['ops']:
  if 'filter' in op:tables.append([None if x>>op['filter']&1 else x for x in range(N)])
  else:tables.append([sum(((x&r).bit_count()%2)<<i for i,r in enumerate(op['rows']))^op['bias'] for x in range(N)])
 pre=ns()-t;out=[];times=[];steps=0
 for w in c['words']:
  t=ns();v=init
  for i in w:
   z=[0]*N
   for x,y in enumerate(tables[i]):
    if y is not None:z[y]+=v[x]
   v=z;steps+=N
  out.append([sum(v),sum(v[::2])-sum(v[1::2])]);times.append(ns()-t)
 return out,dict(pre_ns=pre,init_ns=it,eval_ns=times,point_steps=steps)
def main():
 results=[];certs=[]
 for c in P['cases']:
  t=ns();comp,meta=closure(c);direct_out,dm=direct(c);rec={'n':c['n'],'family':c['family'],'closure':meta,'direct':dm,'direct_outputs':direct_out}
  if comp:
   out,m=run_compiled(c,comp);rec.update(compiled=m,compiled_outputs=out);assert all(x==y for x,y in zip(out,direct_out) if y is not None)
   S,rules,parents=comp;certs.append({'n':c['n'],'family':c['family'],'spaces':[sorted(s) for s in S],'parents':[[p,s,v] for (p,s),v in parents.items()]})
  if c['n']<=P['dense_reference_n_max']:
   ref,rm=dense(c);rec.update(dense=rm,dense_outputs=ref);assert all(x==y for x,y in zip(ref,direct_out) if y is not None)
   if comp:assert ref==out
  rec['pipeline_ns']=ns()-t;results.append(rec)
  print(c['n'],c['family'],meta['status'],meta['widths'],'direct solved',sum(x is not None for x in direct_out),'compile ms',round(meta['compile_ns']/1e6,2),'direct ms',round(sum(dm['eval_ns'])/1e6,2),'compiled ms',round((m['init_ns']+sum(m['eval_ns']))/1e6,2) if comp else '-',flush=True)
 Path('walsh_results.json').write_text(json.dumps(results,indent=2));Path('walsh_certificates.json').write_text(json.dumps(certs,indent=2))
if __name__=='__main__':main()
