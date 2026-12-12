"""Rebuild and compare V52 result files with Python 3.12. No weights or network."""
import csv,hashlib,io,itertools,json,sys,tempfile,zipfile,contextlib,statistics
from collections import Counter,defaultdict
from functools import reduce
from operator import and_
from pathlib import Path
from time import perf_counter_ns
if not __debug__:raise RuntimeError('Run without -O')
root=Path(__file__).resolve().parent
kit=root/'Shape_Qwen_V52_Windows.zip'
hashes={'DISCOVERY':'0d5c766cdffcfeaae8ca07e7adabe0bb653d27634689cae495ec1a7d6e9496eb',
        'STRESS':'9524490ba2a04649408266c063959f04f058c0ac56bd9d0ed69d3ff75fd3a669'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(kit)=='b1717d95bbef1e2ee6f823c7634c58b2cf99402657f428cc0397b8ceca6459f8'
tmp=tempfile.TemporaryDirectory()
with zipfile.ZipFile(kit) as z:z.extractall(tmp.name)
sys.path.insert(0,tmp.name)
import qwen52 as q,stress,review,engine,verify,compare,tasks
G=verify.language('pair')
assert len(G)==34
def emit(name,data):
 if isinstance(data,list):
  f=io.StringIO(newline='')
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data);data=f.getvalue()
 path=root/name
 if path.exists():assert path.read_bytes()==data.encode(),name
 else:path.write_bytes(data.encode())
def bits(A,C):
 buckets=defaultdict(list)
 for i in range(16):buckets[tuple(G[c][i] for c in C)].append(i)
 return sorted((b for b in buckets.values() if not common(A,b)),key=lambda b:sum(2**i for i in b))
def common(A,b):return reduce(and_,(A[i] for i in b),15)
def witness(A,b):
 b=b[:]
 for i in b[:]:
  if not common(A,[j for j in b if j!=i]):b.remove(i)
 assert not common(A,b) and all(common(A,[j for j in b if j!=i]) for i in b)
 return b
def mark(b):return ' '.join(format(i,'04b') for i in b)
def split(c,b):return len({G[c][i] for i in b})>1
def digits(opts,p):return sorted({int(c[len(p)]) for c in opts if c.startswith(p)})
def check_trace(A,x,item,solutions):
 C=x['result']['code']; T=x['trace'];guided=item['arm']=='obligation'
 assert x['status']=='ok' and len(C)<=4 and len(C)==len(set(C))
 assert verify.valid(A,G,C)==bool(item['valid'])
 bad=bits(A,C)
 assert bool(bad)!=bool(item['valid']) and (not bad or len(C)==4)
 if not bad:verify.check(A,'pair',C,x['result']['decoder'])
 lost=0;forced=extra=alter=limited=0
 for s,c in enumerate(C):
  b=witness(A,bits(A,C[:s])[0]) if guided else []
  syntax=[w for w in G if w not in C[:s]]
  allowed=[w for w in syntax if not guided or split(w,b)]
  assert c in allowed
  # For every optimal set extending this prefix, some remaining signal
  # must split b. Subsequent choices can be reordered by the same argument.
  surviving=[u for u in solutions if set(C[:s])<=u]
  useful=set(allowed).intersection(set().union(*surviving))-set(C[:s])
  assert bool(useful)==(not lost)
  for d in range(3):
   t=T[3*s+d];a=digits(allowed,c[:d]);f=digits(syntax,c[:d])
   best=lambda js:max(js,key=lambda j:(t['raw'][j],-j))
   j=best(a);good=digits(useful,c[:d])
   assert (a,f,j,j,sum(1<<i for i in b))==(t['allowed'],t['syntax'],int(c[d]),t['chosen'],t['conflict'])
   assert (len(a)==1,j!=best(f),j!=best(range(5)))==(t['forced'],t['changed'],t['changed_raw'])
   forced+=len(f)==1;extra+=len(f)>1==len(a);alter+=len(a)==1 and t['changed'];limited+=a!=f
   if not lost and j not in good:lost=3*s+d+1
   if lost==3*s+d+1:assert len(a)>=2 and good
   events.append(dict(id=item['id'],group=item['group'],arm=item['arm'],digit=s*3+d+1,signal=s+1,
      conflict=mark(b),prefix=c[:d],syntax=''.join(map(str,f)),allowed=''.join(map(str,a)),
      optimal_digits=''.join(map(str,good)),syntax_winner=best(f),chosen=j,first_loss=int(lost==3*s+d+1)))
 assert (not lost)==bool(item['optimal']) and (item['lost_at'] or 0)==(lost+2)//3
 assert forced+extra==item['forced']
 sub=any(u<=set(C) for u in solutions)
 return dict(**item,first_lost_digit=lost or '',optimal_sets=len(solutions),first_choices=len(set().union(*solutions)),
  syntax_forced=forced,additional_forced=extra,changed_and_forced=alter,narrowed=limited,
  contains_optimum=int(sub),unresolved=len(bad),failure_witness=mark(witness(A,bad[0])) if bad else '',
  neural_ns=x['neural_ns'],encode_ns=x['encode_ns'],prompt_tokens=x['initial'],
  label_tokens=sum(x['labels'][:len(C)]),**{k:v for k,v in engine.costs(C).items() if k!='signals'})
def rank_policy(A,ranking,guided):
 # Fixed ordering of 0..4 shared by every position, task and step.
 H=engine.grammar();C=[]
 for step in range(4):
  words,_=engine.options(A,H,C,guided)
  if not words:break
  C.append(min(words,key=lambda w:tuple(ranking.index(k) for k in w)))
 return C
events=[];runs=[];examples=[];pairs=[];ranking=[];groups=defaultdict(list)
bench={};sources=list(tasks.draw(520026))
for key,plan in [('DISCOVERY',q.locked()),('STRESS',stress.locked())]:
 path=root/(key+'_RESULTS_V52.zip');assert sha(path)==hashes[key]
 f=io.StringIO()
 with contextlib.redirect_stdout(f):details=review.review(path,plan)
 emit(key+'.log',f.getvalue());emit(path.with_suffix('.csv').name,details)
 with zipfile.ZipFile(path) as z:meta,R,checks=[json.loads(z.read(k+'.json')) for k in ('manifest','records','checks')]
 assert all(c['tests'][0]==c['tests'][1] and c['delta']==0 for c in checks)
 print(key,'setup',sum(c['setup_ns'] for c in checks),'startup tokens',sum(c['forward'] for c in checks))
 byjob={(x['job']['id'],x['job']['arm']):x for x in R}
 assert len(byjob)==len(R)
 for r in plan['rows']:
  name=r['id'];A=r['answers'];group=r['group'];src=sources[r['index']]
  assert src['id']==name and verify.source(src['spec'])==A==src['answers']
  optimum=len(verify.direct(A)[0])
  solutions=[set(C) for C in itertools.combinations(G,optimum) if verify.valid(A,G,C)]
  exact,stats=engine.exact(A);cover=compare.cover(A)[0]
  assert set(exact) in solutions and set(cover) in solutions
  groups[group].append((name,A,optimum))
  arms=[]
  for arm in ('syntax','obligation'):
   x=byjob[name,arm];item,=[d for d in details if d['id']==name and d['arm']==arm]
   assert optimum==item['optimum']
   entry=check_trace(A,x,item,solutions);runs.append(entry);arms.append(entry)
  a,b=arms
  t,u=[byjob[name,arm]['trace'] for arm in ('syntax','obligation')]
  k=next(i for i,(v,w) in enumerate(zip(t,u)) if v['chosen']!=w['chosen'])
  assert all(v['raw']==w['raw'] for v,w in zip(t[:k+1],u[:k+1])) and u[k]['changed']
  pairs.append(dict(id=name,group=group,valid_gain=b['valid']-a['valid'],optimal_gain=b['optimal']-a['optimal'],
       divergent_digit=k+1,divergence_forced=int(u[k]['forced']),first_same=int(k>=3),signal_saving=a['signals']-b['signals']))
  examples.append(dict(id=name,group=group,table=A,spec=src['spec'],optimum=optimum,all_shortest=[sorted(u) for u in solutions],
    exact=exact,stats=stats,cover=cover,greedy=compare.policy(A,'greedy',False)[0],greedy_guided=compare.policy(A,'greedy',True)[0]))
emit('traces.csv',events);emit('diagnostics.csv',runs);emit('pairs.csv',pairs)
emit('certificates.json',json.dumps(examples,indent=2)+'\n')
for group,rows in groups.items():
 print(group,len(rows),'distinct',len({tuple(A) for n,A,k in rows}))
 for guided in [False,True]:
  arm='obligation' if guided else 'syntax'
  subset=[r for r in runs if r['group']==group and r['arm']==arm]
  print(arm,'lost digit',Counter(x['first_lost_digit'] for x in subset),'first',Counter(x['code'][:3] for x in subset))
  for order in itertools.permutations('01234'):
   order=''.join(order);valid=optimal=total=0
   for n,A,k in rows:
    C=rank_policy(A,order,guided);ok=verify.valid(A,G,C);valid+=ok;optimal+=ok and len(C)==k;total+=len(C)
   ranking.append(dict(group=group,arm=arm,order=order,valid=valid,optimal=optimal,signals=total))
  block=ranking[-120:]
  print('static digit rankings',[(metric,min(vals),statistics.median(vals),max(vals),sum(x>=sum(r[metric] for r in subset) for x in vals)) for metric in ['valid','optimal'] for vals in [[v[metric] for v in block]]])
emit('fixed_orders.csv',ranking)
# Post hoc. Freeze the first measurement, then ordinary maximum coverage.
# Rebuild conflicts from the public inputs, never from an optimal answer.
def finish(A,C):
 Gm=engine.grammar()
 E=compare.conflicts(A)
 H={w:sum(1<<i for i,e in enumerate(E) if split(w,e)) for w in Gm}
 left=(1<<len(E))-1
 for c in C:left&=~H[c]
 while left and len(C)<4:
  c=max((w for w in Gm if w not in C),key=lambda w:(left&H[w]).bit_count())
  left&=~H[c];C.append(c)
 assert verify.valid(A,G,C)==(left==0)
 return C
hybrid=[];starts=[]
for group,rows in groups.items():
 for n,A,k in rows:
  assert finish(A,[])==compare.policy(A,'greedy',False)[0]
  opts=engine.options(A,engine.grammar(),[],True)[0]
  E=compare.conflicts(A)
  coverage={c:sum(split(c,b) for b in E) for c in G}
  for c in G:
   C=finish(A,[c]);ok=verify.valid(A,G,C)
   starts.append(dict(id=n,group=group,first=c,guided=int(c in opts),coverage=coverage[c],
        tied_top=int(coverage[c]==max(coverage.values())),valid=int(ok),optimal=int(ok and len(C)==k),code=' '.join(C)))
  for arm in ('syntax','obligation'):
   entry,=[e for e in runs if e['id']==n and e['arm']==arm]
   first=entry['code'].split()[0]
   C=finish(A,[first])
   hybrid.append(dict(id=n,group=group,arm=arm,code=' '.join(C),valid=int(verify.valid(A,G,C)),optimal=int(verify.valid(A,G,C) and len(C)==k)))
 for arm in ('syntax','obligation'):
  L=[d for d in hybrid if d['arm']==arm and d['group']==group]
  print('hybrid',group,arm,'valid',sum(d['valid'] for d in L),'optimal',[d['id'] for d in L if d['optimal']])
emit('handoff.csv',hybrid)
emit('all_starts.csv',starts)
for group,rows in groups.items():
 for key in ('tied_top','guided','all'):
  S=[d for d in starts if d['group']==group and d.get(key,1)]
  print(group,key,len(S),'trials','optimal on',len({d['id'] for d in S if d['optimal']}),'tasks')

if '--bench' in sys.argv:
 for group,rows in groups.items():
  for method,selector in [('greedy',lambda A:compare.policy(A,'greedy',False)),('recursive',lambda A:(lambda C:(C,engine.decode(A,engine.grammar(),C)))(engine.exact(A)[0])),('cover',lambda A:(lambda C:(C,engine.decode(A,engine.grammar(),C)))(compare.cover(A)[0]))]:
   timings=[]
   for rep in range(11):
    t=perf_counter_ns();out=[selector(A) for _,A,_ in rows];s=perf_counter_ns()
    for (_,A,k),(C,D) in zip(rows,out):verify.check(A,'pair',C,D)
    e=perf_counter_ns()
    if rep:timings.append((s-t,e-s))
   bench[group+' '+method]=timings
 print('LOCAL_NS',json.dumps(bench))
tmp.cleanup()
print('Verified all records, schedules, decoder results, masks, first loss positions and controls.')
