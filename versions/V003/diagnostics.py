from v3 import *
from test_v3 import all_solutions
p=protocol();live={t['id']:{s[:i] for s in all_solutions(t) for i in range(t['n']+1)} for t in p['tasks']}
results={}
for line in (ROOT/'offline_traces.jsonl').open():
    row=json.loads(line);d=results.setdefault(row['mode'],{}).setdefault(row['arm'],{'expanded':0,'dead_expansions':0,'runs_with_duplicate':0,'runs':0})
    d['runs']+=1;d['runs_with_duplicate']+=bool(row['duplicate_candidates'])
    for e in row['trace']:
        if 'logits' in e:
            d['expanded']+=1;d['dead_expansions']+=tuple(e['prefix']) not in live[row['task']]
(ROOT/'offline_diagnostics.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
