import json
from pathlib import Path
R=json.loads(Path('results.json').read_text());A=json.loads(Path('ablation_results.json').read_text());n=0
for r in R:
    if r['rep']!=0 or r['method']!='recursive_core':continue
    a=next(x for x in A if x['rep']==0 and x['method']=='flat_core' and x['name']==r['name'])
    assert r['status']==a['status']
    assert [e['lemma'] for e in r['events'] if e['depth']==0 and e['type']=='lemma']==[e['lemma'] for e in a['events'] if e['type']=='lemma'];n+=1
assert n==33
print('identical top-level core sequences',n)
