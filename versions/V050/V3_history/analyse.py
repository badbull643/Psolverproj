import json,hashlib,math,itertools,collections,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import v3_safe as v
# Pass directory containing uploaded records; defaults to parent.
R=Path(sys.argv[1]) if len(sys.argv)>1 else P.parent
pr=json.loads((P/'protocol.json').read_text()); tasks={t['id']:t for t in pr['tasks']}
rows=[json.loads(x) for x in (R/'v3_local_generations.jsonl').read_text().splitlines()]; meta=json.loads((R/'v3_local_manifest.json').read_text()); summ=json.loads((R/'v3_local_summary.json').read_text())
assert v.sha(P/'protocol.json')==meta['protocol_sha256']; assert v.sha(Path(v.__file__))==meta['runner_sha256']; assert len(rows)==len(pr['schedule']); assert v.summary(rows)==summ
sols={}; live={}; solver=[]
for id,t in tasks.items():
    s=time.perf_counter_ns()
    # independent sparse enumeration: index combinations, not assess/valid.
    sol=[]; checks=0
    for w in range(t['k']+1):
        for idx in itertools.combinations(range(t['n']),w):
            checks+=1
            if all(sum((m>>i)&1 for i in idx)%2==b for m,b in t['rows']): sol.append(tuple(int(i in idx) for i in range(t['n'])))
    elapsed=time.perf_counter_ns()-s
    sols[id]=sol;live[id]={x[:j] for x in sol for j in range(len(x)+1)}
    srow=v.run_one(t,'S',v.Toy('neutral'),22601+int(id[1:]),pr['budget'])
    solver.append(dict(task=id,solutions=[''.join(map(str,x)) for x in sol],enumerated=checks,enum_ns=elapsed,uniform_decisions=srow['decisions'],uniform_success=srow['success'],uniform_wall_ns=srow['wall_ns']))
metrics={a:collections.Counter() for a in v.ARMS}; per=[]; certs=collections.Counter(); repeated_logits={}; max_logit_diff=0.; total_replay=0
for r,spec in zip(rows,pr['schedule']):
    assert all(r[k]==spec[k] for k in ('task','arm','seed')); assert r['decision_budget']==pr['budget']; t=tasks[r['task']]; l=live[r['task']]; a=r['arm']; c=collections.Counter(); probs=[]; leaves=[]
    class Recorded:
        def start(self,t): self.forward=0;self.prefill=0; self.i=iter([e for e in r['trace'] if 'logits' in e]);self.count=0
        def score(self,p):
            e=next(self.i); assert tuple(e['prefix'])==p;self.count+=1;return tuple(e['logits'])
    rr=v.run_one(t,a,Recorded(),r['seed'],pr['budget']);
    # JSON converts integer keys to strings; preserve exact trace replay.
    assert json.loads(json.dumps(rr['trace']))==r['trace']
    for k in ('answer','success','decisions','full_candidates','duplicate_candidates','pruned_children','dead_ends'):assert rr[k]==r[k]
    for e in r['trace']:
        if 'leaf' in e:
            p=tuple(e['leaf']); assert e['valid']==(p in sols[r['task']]);leaves.append(p);continue
        p=tuple(e['prefix']); c['expanded']+=1;c['dead_expanded']+=p not in l
        for bit,cert in e['excluded'].items():
            assert v.replay(t,p+(int(bit),),cert);assert p+(int(bit),) not in l;certs[cert['kind']]+=1;total_replay+=1
        if 'logits' not in e: c['no_logit_deadends']+=1;continue
        z=e['logits'];assert all(math.isfinite(x) for x in z); c['queries']+=1;c['dead_queries']+=p not in l
        key=(r['task'],p)
        if key in repeated_logits:max_logit_diff=max(max_logit_diff,max(abs(x-y) for x,y in zip(z,repeated_logits[key])))
        else:repeated_logits[key]=z
        p1=1/(1+math.exp(z[0]-z[1]));prob=(1-p1,p1);allowed=[b for b in (0,1) if str(b) not in e['excluded']]; viable=[b for b in (0,1) if p+(b,) in l]
        c['excluded_mass_sum']+=sum(prob[int(b)] for b in e['excluded']);c['forced_queries']+=len(allowed)==1
        c['forced_against_argmax']+=len(allowed)==1 and allowed[0]!=max((0,1),key=lambda b:z[b])
        if p in l:
            c['live_queries']+=1;c['raw_viable_mass_sum']+=sum(prob[b] for b in viable);c['masked_viable_mass_sum']+=sum(prob[b] for b in viable)/sum(prob[b] for b in allowed)
            c['raw_argmax_viable']+=max((0,1),key=lambda b:z[b]) in viable
        if 'chosen' in e: c['chosen_dead_child']+=p+(e['chosen'],) not in l
    assert c['queries']==r['decisions']; assert len(leaves)==r['full_candidates'];assert (tuple(r['answer']) in sols[r['task']]) if r['success'] else r['answer'] is None
    metrics[a].update(c);per.append(dict(task=r['task'],arm=a,success=r['success'],answer=''.join(map(str,r['answer'])) if r['answer'] else None,decisions=r['decisions'],full_candidates=r['full_candidates'],wall_ms=r['wall_ns']/1e6,**c))
out=dict(manifest_verified=True,summary_verified=True,trace_replays=len(rows),certificates=certs,max_repeated_prefix_logit_difference=max_logit_diff,summary=summ,metrics=metrics,per_run=per,solver=solver,hashes={p:v.sha(R/p) for p in ('v3_local_generations.jsonl','v3_local_summary.json','v3_local_manifest.json')})
(P/'analysis.json').write_text(json.dumps(out,indent=2));print(json.dumps(dict(metrics=metrics,solver=solver,certificates=certs,max_logit_diff=max_logit_diff,per_run=[{k:x[k] for k in ('task','arm','decisions','answer','dead_queries','forced_queries')} for x in per]),indent=2))
