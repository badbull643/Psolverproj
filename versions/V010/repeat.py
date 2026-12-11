"""Post-primary timing repetitions with same frozen words; alternating method order."""
import json,statistics,time
from pathlib import Path
from walsh import P,closure,run_compiled,direct
base=json.loads(Path('walsh_results.json').read_text());records=[]
for i,c in enumerate(P['cases']):
 r=base[i];rounds=[]
 for rep in range(3):
  if rep%2: do,dm=direct(c)
  co,cm=closure(c)
  if co:out,ct=run_compiled(c,co);assert out==r['compiled_outputs']
  if not rep%2:do,dm=direct(c)
  assert do==r['direct_outputs'];assert cm['status']==r['closure']['status']
  rounds.append(dict(compile_ns=cm['compile_ns'],compiled_batches={str(b):cm['compile_ns']+ct['init_ns']+sum(ct['eval_ns'][:b]) for b in P['batch_sizes']} if co else None,direct_batches={str(b):sum(dm['eval_ns'][:b]) for b in P['batch_sizes']}))
 records.append(dict(n=c['n'],family=c['family'],rounds=rounds))
Path('repeated_timings.json').write_text(json.dumps(records,indent=2))
for b in map(str,P['batch_sizes']):
 pairs=[(statistics.median(x['compiled_batches'][b] for x in r['rounds']),statistics.median(x['direct_batches'][b] for x in r['rounds'])) for r in records if r['rounds'][0]['compiled_batches']]
 print(b,'sum of case medians ms',round(sum(x for x,y in pairs)/1e6,3),round(sum(y for x,y in pairs)/1e6,3),'compiled wins',sum(x<y for x,y in pairs))
