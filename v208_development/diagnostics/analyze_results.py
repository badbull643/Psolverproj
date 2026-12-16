"""Post-primary descriptive gate computation; no changes to worker or score."""
import json,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=json.loads((R/'summary.json').read_text())
rows=s['rows'];g=collections.defaultdict(dict)
for r in rows:g[r['cohort']+'/'+r['id']][r['mode']]=r
P=[(k,v['v207'],v['v208']) for k,v in g.items()]
common=[(k,a,b) for k,a,b in P if a['correct'] and b['correct']]
gains=[(k,a,b) for k,a,b in P if not a['correct'] and b['correct']]
losses=[(k,a,b) for k,a,b in P if a['correct'] and not b['correct']]
ex=[(k,a,b) for k,a,b in gains if b['partition']=='exposed']
fr=[(k,a,b) for k,a,b in gains if b['partition']=='fresh']
proofs=('proof/symbolic-statistic','proof/compact-symbolic-fibre')
def new(b):return any(b['proof_counts'].get(x) for x in proofs)
def economics(xs):
    return dict(n=len(xs),v207_paid=sum(a['paid'] for _,a,b in xs),v208_paid=sum(b['paid'] for _,a,b in xs),v207_replay=sum(a['replay_paid'] for _,a,b in xs),v208_replay=sum(b['replay_paid'] for _,a,b in xs),v207_cpu=sum(a['cpu'] for _,a,b in xs),v208_cpu=sum(b['cpu'] for _,a,b in xs))
controls=[r for r in rows if r['mode'] not in ('v207','v208')]
bad=[r for r in rows if r['verified'] and not r['correct'] or r['error'] or r['exit']!=0 or r['watchdog']]
newcommon=[(k,a,b) for k,a,b in common if new(b)]
freshproofs=collections.Counter(p for _,a,b in fr for p in proofs if b['proof_counts'].get(p))
ex_nonsource=sum(not b['source'] for _,a,b in ex)
econ=economics(newcommon)
gates={
 'zero_correctness_integrity_process_errors':not bad,
 'retain_all_matched_v207':not losses,
 'exposed_20_gains_and_8_non_source':len(ex)>=20 and ex_nonsource>=8,
 'fresh_4_gains_both_new_interiors':len(fr)>=4 and all(freshproofs[p] for p in proofs),
 'old_library_no_new_interiors':all(not new(r) for r in controls if r['mode']=='v208-old-library'),
 'leaves_no_symbolic_root':all(r['root']!='proof/symbolic-root' for r in controls if r['mode']=='v208-leaves'),
 'matched_new_interior_paid_reduction':econ['n']>0 and econ['v208_paid']<econ['v207_paid'],
}
out=dict(gates=gates,pass_all=all(gates.values()),pairs=len(P),gains=len(gains),losses=[k for k,a,b in losses],exposed_gains=len(ex),exposed_source_gains=len(ex)-ex_nonsource,exposed_non_source_gains=ex_nonsource,fresh_gains=len(fr),fresh_interiors=freshproofs,all_paid=economics(P),common=economics(common),new_common=econ,errors=bad,controls={m:dict(correct=sum(r['correct'] for r in controls if r['mode']==m),new_interiors=sum(new(r) for r in controls if r['mode']==m),total=sum(r['mode']==m for r in controls)) for m in ('v208-old-library','v208-leaves')},fresh=[b for k,a,b in P if b['partition']=='fresh'],unresolved=collections.Counter(b['reason'] for k,a,b in P if not b['correct']),interiors={p:sum(b['proof_counts'].get(p,0)>0 for _,a,b in P if b['correct']) for p in proofs},external=collections.Counter('literal_confirmed' if b['external'].get('verified') else 'literal_unsupported' for _,a,b in P if b['correct'] and b['root'] in ('proof/compact-product','proof/symbolic-root','proof/semantic-root') and b['external'] is not None),gain_cases=[k for k,a,b in gains],new_common_cases=[k for k,a,b in newcommon])
(R/'diagnostics/gates.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('fresh','gain_cases','new_common_cases','errors')},indent=1))
