"""Post-run CP47 audit; never available to the candidate."""
import collections,hashlib,json,sys,time
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O,curriculum as CU,scoped_proof as C,worker,residual_unified as U
from psolve import construction_learning as CL,goal_revision as GR,goal_construction as GD,body_feedback as BF,proof_rules as Q,proof_transfer as PT
from psolve.program_kernel import Invalid
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return dict(sha256=h.hexdigest(),bytes=p.stat().st_size)
r=read(root/'out'/'result.json');audit=read(root/'replay.json');data=read(root/'input.json')
assert r['identity']['source']==worker.source_hash() and audit['empty_startup_verified']
require_complete=r['status']=='completed' and audit['status']=='replayed_curriculum'
a=O.Arena();m=U.Meter(160_000_000,time.monotonic()+180)
proofs=[];branches=[];cat=None;entries=();prior_wires={};root_wires={}
if require_complete:
    state=a.unpack(read(root/'out'/'checkpoint.json')['state'])
    cat=CU.choice_catalogue(a,state.args[4]);_,entries=CL.verify_catalogue(a,m,cat,64)
    for report,raw in zip(audit['reports'],state.args[3].args):
        row=dict(report);i=row['claim_ordinal'];prior_wires[row['branch']]=a.pack(CU.choice_catalogue(a,raw.args[6]));root_wires[row['branch']]=a.pack(raw.args[0].args[1])
        row['claim']='endogenous practice task' if i is None else data['tasks'][i]['mission']['term']
        if row['outcome']=='certified':
            assert i!=6
            q=raw.args[0].args[1];p=raw.args[2];assert C.replay(a,m,q,p)
            proofs.append(dict(branch=row['branch'],task=a.pack(q),certificate=a.pack(p)))
        branches.append(row)
baseline={tag:{(x['claim_ordinal'],x['mode']):x for x in read(root.parent/(tag+'-exposed')/'SUMMARY.json')['branches']} for tag in ('cp40','cp44','cp45','cp46')}
for row in branches:
    for tag,b in baseline.items():
        p=b.get((row['claim_ordinal'],row['mode']))
        if p:row[tag+'_outcome']=p['outcome'];row[tag+'_paid']=p['total_branch_paid']
counts=collections.defaultdict(collections.Counter);samples=[];last=None
keys=(b'"status":"task_checked_result"',b'"status":"population_comparison_used"',b'"status":"goal_revision_',b'"status":"construction_choice_used"',b'"status":"goal_construction_blocked"',b'"status":"admitted"',b'"status":"proof_transfer_')
for line in (root/'out'/'events.jsonl').open('rb'):
    if not any(k in line for k in keys):continue
    z=json.loads(line);e=z['event']
    if e['status']!='curriculum_engine_event':continue
    b=e['branch'];v=e['event'];s=v['status']
    if b!=last:
        last=b;memo={};A=O.Arena();M=U.Meter(160_000_000,time.monotonic()+180);comparisons={};spaces={};offers=set();chosen=set();admitted=set();body_offers=set();body_uses=set();transfer_plans=set();transfer_receipts=set();inherited=A.unpack(prior_wires[b]) if b in prior_wires else None
    def decode(k):return A.unpack(v[k])
    if s.startswith('proof_transfer_'):
        if inherited is None:raise AssertionError('missing inherited catalogue history')
        if s=='proof_transfer_offered':
            t=decode('task');ps=decode('plans')
            assert t is A.unpack(root_wires[b]) and PT.plans(A,M,t,inherited) is ps
            _,es=CL.verify_catalogue(A,M,inherited,64)
            for p in ps.args:
                assert all(f.args[0] in es for f in p.args[4].args)
                transfer_plans.add(p)
            counts[b]['transfer_plans']+=len(ps.args)
        elif s=='proof_transfer_refused':
            p=decode('plan');assert p in transfer_plans
            try:PT.execute(A,M,p.args[0],inherited,p)
            except Invalid as ex:assert str(ex)==v['reason']
            else:raise AssertionError('unreproducible transfer refusal')
        elif s=='proof_transfer_replayed':
            r0=decode('receipt');p,_,proof=r0.args
            assert p in transfer_plans and PT.execute(A,M,p.args[0],inherited,p) is r0
            transfer_receipts.add(r0)
        elif s=='proof_transfer_used':
            r0=decode('receipt');rr=decode('result');p,_,proof=r0.args
            assert r0 in transfer_receipts and rr is memo[p.args[0]] and rr.args[2] is proof
            assert C.replay(A,M,p.args[0],proof)
            counts[b]['transfer_cross_shape_used']+=all(CL.shape(A,M,f.args[0].args[2].args[0]) is not CL.shape(A,M,p.args[0].args[0]) for f in p.args[4].args)
        counts[b][s]+=1
        samples.append(dict(branch=b,index=z['index'],hash=z['hash'],event=v))
        continue
    if s=='admitted':
        if v['rule']=='elementary-replace' and 'task' not in v:
            g=decode('goal');p=decode('payload');ns=Q.checked_premises(A,M,g,v['rule'],p.args)
            admitted.add(A.call('evidence/inference',g,A.symbol(v['rule']),p,A.seq(*ns)))
        continue
    if s=='task_checked_result':
        q=decode('task');rr=decode('result');assert rr.args[0] is q;memo[q]=rr;continue
    if s=='population_comparison_used':
        batch,rr=decode('batch'),decode('result')
        assert memo[rr.args[0]] is rr
        comparisons[rr]=batch;counts[b][s]+=1;continue
    if s=='goal_revision_generated':
        space,rr=decode('space'),decode('population')
        t,d,recipes=space.args
        assert rr in comparisons
        prior=GR.request(A,M,t,comparisons[rr],rr,memo)
        if d.op=='goal/body-demand':
            assert d.args[0] is prior
            BF.live(A,M,t,d,memo)
            for trace in d.args[1].args:
                assert all(e in admitted for e in trace.args)
            assert BF.candidates(A,M,t,d) is recipes
            counts[b]['body_spaces']+=1;counts[b]['body_recipes_generated']+=len(recipes.args)
        else:
            assert prior is d
            GR.live(A,M,t,d,memo)
            assert GR.candidates(A,M,t,d) is recipes
            counts[b]['fallback_spaces']+=1
        assert t not in spaces
        spaces[t]=space;counts[b]['recipes_generated']+=len(recipes.args)
    elif s=='goal_revision_proposed':
        o=decode('offer');t,d,recipe,key,edge,i=o.args
        assert spaces[t].args[1] is d and spaces[t].args[2].args[i.atom] is recipe
        assert GD.recipe_value(A,M,t,d,recipe.args[0]) is recipe.args[1]
        offers.add(o)
        if d.op=='goal/body-demand':body_offers.add(o);counts[b]['body_proposed']+=1
    elif s=='goal_revision_used':
        use=decode('evidence');o,rr=use.args
        assert o in offers and memo[o.args[0]] is rr
        GD.use_parts(A,M,use)
        chosen.add(use)
        if o.args[1].op=='goal/body-demand':body_uses.add(o);counts[b]['body_used']+=1
    elif s=='goal_construction_blocked':
        blocked=decode('evidence');o,k,reason=blocked.args
        if not GD.is_revision(o.args[1]):continue
        if o.args[1].op=='goal/body-demand':counts[b]['body_blocked_premise_'+str(k.atom)]+=1
        assert o in offers
        counts[b]['revision_blocked_premise_'+str(k.atom)]+=1
        continue
    elif s=='construction_choice_used':
        use=decode('evidence');origin=use.args[0].args[1]
        if origin.op=='definition/choice-origin-single' and GD.is_revision(origin.args[3].args[0].args[1]):
            counts[b]['inherited_revision_consumed']+=1
            if origin.args[3].args[0].args[1].op=='goal/body-demand':counts[b]['body_inherited_consumed']+=1
        continue
    else:continue
    counts[b][s]+=1
    # Save exact representative payloads, every actual use and one sample
    # per branch/type; full raw event stream separately hashed.
    if counts[b][s]==1 or s=='goal_revision_used' or (s=='goal_revision_generated' and d.op=='goal/body-demand'):samples.append(dict(branch=b,index=z['index'],hash=z['hash'],event=v))
for row in branches:row['revision_events']=dict(counts[row['branch']])
summary=dict(schema='cp47-exposed-summary-1',status=r['status'],replay_status=audit['status'],source_sha256=r['identity']['source'],proofs_replayed=len(proofs),empty_startup_verified=audit['empty_startup_verified'],paid=r['paid'],training_recipes=len(entries),branches=branches,event_counts=dict(sum(counts.values(),collections.Counter())),primary_discovery=False)
save(root/'SUMMARY.json',summary)
save(root/'PROOF_ARCHIVE.json',dict(proofs=proofs,revision_samples=samples,catalogue=None if cat is None else a.pack(cat),limitation='Checked root proofs, representative exact B payloads, verified owned populations, body trace admission, revised recipe origins, exact inherited transfer plans and fresh consuming proof receipts. Full raw chain held separately. No claim of independent mathematical discovery.'))
files=['out/events.jsonl','out/checkpoint.json','out/result.json','input.json','config.json','replay.json','SUMMARY.json','PROOF_ARCHIVE.json','FROZEN_MANIFEST.json','freeze_commit.txt','replay_script.sha256']
save(root/'ARTIFACT_HASHES.json',{f:digest(root/f) for f in files})
print(json.dumps({k:v for k,v in summary.items() if k!='branches'},indent=2))
for row in branches:print(row['branch'],row['claim_ordinal'],row['mode'],row['outcome'],row['total_branch_paid'],row['revision_events'])
