from pathlib import Path
import json,sys,collections,time,statistics
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'kit'))
from engine import *
import verify,compare
from tasks import draw
now=time.perf_counter_ns
def test(rec,num,seed):
 A=rec['answers']
 times={};out=dict(task=rec,times_ns=times)
 def measure(name,fn,*args):
  t=now();v=fn(*args);times[name]=now()-t;return v
 assert measure('encoding_check',verify.source,rec['spec'])==A
 for kind in ['raw','xor2','affine','pair','deep']:
  code,stats=measure(kind,exact,A,kind)
  ans,tries=measure('direct_'+kind,verify.direct,A,kind,2 if kind=='deep' else 4)
  assert (ans is None and code is None) or len(code)==len(ans)
  out[kind]=dict(stats=stats,direct_tests=tries,n=None)
  if code is not None:
   proof=measure('render_'+kind,explain,A,code,kind)
   measure('check_'+kind,verify.check,A,kind,code,proof['decoder'])
   out[kind].update(n=len(code),proof=proof,code=code)
 opt=out['pair']['n']
 ans,n,E,H,F,S=measure('setcover',compare.cover,A)
 assert len(ans)==opt
 verify.check(A,'pair',ans,decode(A,grammar(),ans))
 out['explicit']=dict(code=ans,nodes=n,edges=len(E),max_edge=max(map(len,E),default=0))
 pair=measure('onlypairs',compare.cover,A,2)[0]
 out['onlypairs']=dict(n=len(pair),valid=decode(A,grammar(),pair)!=None)
 fixed=measure('fixed',exact,[a&-a for a in A])[0]
 out['fixed']=len(fixed)
 out['room']=measure('room',compare.room,A)
 out['policies']={}
 ref=seed*1000+num
 t=now()
 for g in (False,True):
  for method in ['short','greedy','random']:
   r=compare.Random(ref);key=method+('_guided' if g else '')
   tick=now();cs=[compare.policy(A,method,g,r) for _ in range(64 if method=='random' else 1)]
   times[key]=now()-tick
   out['policies'][key]=[dict(code=c,valid=d!=None,optimal=d!=None and len(c)==opt) for c,d in cs]
   for c,d in cs:
    if d!=None:assert len(c)>=opt
 times['policies_total']=now()-t
 return out
def summarize(rows):
 for g in ['all','network','choice','vote','exclude']:
  rs=[r for r in rows if g=='all' or r['task']['family']==g]
  print(g,len(rs),'distinct',len(set(tuple(x['task']['answers']) for x in rs)))
  for kind in ['raw','xor2','affine','pair','deep']:
   print(kind,sorted(Counter(r[kind]['n'] if r[kind]['n']!=None else 99 for r in rs).items()),'nodes',sum(r[kind]['stats']['nodes'] for r in rs))
  print('pair < raw, pair < affine, worse than affine, deep <=2 < pair, fixed loses, paircheck invalid, mixed guided',
    *[sum(items) for items in zip(*[(r['pair']['n']<r['raw']['n'],r['pair']['n']<r['affine']['n'],r['pair']['n']>r['affine']['n'],r['deep']['n']!=None and r['pair']['n']>2,r['fixed']>r['pair']['n'],not r['onlypairs']['valid'],0<r['room']['gkeeps']<r['room']['guided']) for r in rs])])
  print('Cost of pair code totals', {k:sum(r['pair']['proof']['cost'][k] for r in rs) for k in ['signals','uses','distinct','gates']})
  for key in rs[0]['policies']:
   a=[x for r in rs for x in r['policies'][key]]
   print(key,len(a),sum(x['valid'] for x in a),sum(x['optimal'] for x in a))
 print('Aggregate ms', {k:round(sum(x['times_ns'].get(k,0) for x in rows)/1e6,3) for k in rows[0]['times_ns']})
def run(seed,folder):
 t=now();data=[]
 with (folder/str(seed)).with_suffix('.jsonl').open('w') as f:
  for j,rec in enumerate(draw(seed)):
   r=test(rec,j,seed);data.append(r);print(json.dumps(r,separators=(',',':')),file=f,flush=True)
 summarize(data);print('elapsed seconds',(now()-t)/1e9)
if __name__=='__main__':run(int(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else R)
