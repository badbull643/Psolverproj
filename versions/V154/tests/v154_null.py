"""Fixed independent expensive, entirely changing dependency values.
Same reuse mechanism and policy. No fit or time threshold."""
from v154_experiment import *
def main():
 f=protocol();x,k=T.var('x'),T.var('k')
 # Different exact bound on every snapshot. The score does substantial
 # work, but no complete region input key can recur across invocations.
 score=T.total(k,T.integers(1,T.param('N')),((k*x[1]+k*k)%89),k%11!=0)
 q=T.image(x,T.param('rows'),T.wrap((x[0],score)))
 case=[{'N':2048+i,'rows':tuple((j,100*i+j) for j in range(24))} for i in range(16)]
 out=[]
 for mode in ('wire','coarse','adaptive'):
  e=None if mode=='wire' else (E.Evaluator('coarse') if mode=='coarse' else L.Adaptive(**learn_kw(f,4)))
  t=time.process_time_ns();values=[R.encode(T.fast(q)(env) if e is None else e.evaluate(q,env)) for env in case]
  z=dict(mode=mode,values=values,cpu_ns=time.process_time_ns()-t)
  if e:z['evaluator']=e.report()
  if out:assert values==out[0]['values']
  if mode=='adaptive':
   d=z['evaluator']['selection'];replay_decision(d)
   assert not d['selected'];assert all(r[L.REPEATS]==0 for r in R.decode(d['rows']))
  out.append(z);print(mode,round(z['cpu_ns']/1e9,4),z.get('evaluator',{}).get('active',{}).get('counts',{}),flush=True)
 save(ROOT/'null.json',out)
if __name__=='__main__':main()
