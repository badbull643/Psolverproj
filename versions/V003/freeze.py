"""Fixed synthetic instance generator; not run by local experiment."""
from v3 import *
rng=random.Random(226031)
tasks=[]
for ident,n,k,m in [('S1',12,3,8),('S2',14,3,9),('S3',16,4,10)]:
    hidden=sum(1<<i for i in rng.sample(range(n),k)); rows=[]
    while len(rows)<m:
        a=rng.randrange(1,1<<n)
        if parity(a&hidden)==0 and [a,0] not in rows:rows.append([a,0])
    while True:
        a=rng.randrange(1,1<<n)
        if parity(a&hidden):break
    tasks.append({'id':ident,'n':n,'k':k,'rows':rows+[[a,1]]})
schedule=[]
for t in tasks:
    arms=list(ARMS);rng.shuffle(arms)
    for a in arms:schedule.append({'task':t['id'],'arm':a,'seed':22601+int(t['id'][1:])})
p={'version':'decoding-v3-smoke','tasks':tasks,'schedule':schedule,'budget':48,'primary':'C vs B: sparse parity prefix pruning with same sampled DFS frontier. Secondary D vs C: soft lower bound bias; E vs D: best-first vs sampled DFS (not matched policies); B vs A: no-repeat frontier vs restart. S: model-free uniform logits with D algorithm. All share forced digit grammar.','settings':{'n_ctx':1024,'n_batch':256,'soft_penalty':1.5,'depth_bonus_best_first':1.5,'temperature':1,'fixed_model_calls_per_run_max':48},'generator_seed':226031,'stopping':'First verified leaf or decision budget. No changes after freeze. Smoke test only.'}
f=ROOT/'protocol.json';f.write_text(json.dumps(p,indent=2)+'\n');(ROOT/'PROTOCOL.sha256').write_text(sha(f)+'  protocol.json\n');print(sha(f))
