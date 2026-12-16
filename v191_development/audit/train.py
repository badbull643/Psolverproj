"""Train on exposed regression + source-frozen small curriculum only.
Prove each candidate from a literal task, then erase concrete bindings.
No reference answers or primary outcomes are read during admission.
"""
import argparse,collections,concurrent.futures,json,time
from pathlib import Path
from psolve import mission as M,mission_engine as E,reasoning as R,discovery_engine as A,discovery_rules as DR,inference_vm as F,denotation as N,hyper_program as H,residual_unified as U,program_kernel as K
ROOT=Path(__file__).resolve().parents[1]
def worker(j):
    d=M.normalize(E.read(ROOT/j['input']));t=R.decode(d['term']);p=d['parameters'];starts=[]
    if t.op=='count':starts.append('finite_goal')
    if H.eligible(t):
        starts+=['subset_goal','ground']
    if DR.real_candidate(t):starts.append('real_goal')
    results=[]
    for start in starts:
        deadline=time.monotonic()+6;m=U.Meter(j['cap']//2,deadline);a={'input':start,'origin':j['cohort']+'/'+j['id']}
        try:
            if start=='finite_goal':
                x=N.Goal.lower(d,m);n=len(x.live)
                if n<3 or n!=len(x.e.slots) or any(len(z)!=n for z in x.e.slots):raise U.Unsupported('not common bijection carrier')
            elif start=='ground':
                g=H.Ground(t,p,m);mask,edges,grounding=g.generate();x=(mask,edges,tuple(g.w))
            else:x=(t,p)
            v,proof=F.synthesize(start,x,m);pr={'op':'inference','proof':proof}
            if start=='finite_goal':pr={'op':'lower','body':pr}
            if start=='ground':pr['grounding']=grounding
            cert={'kind':'v191_discovery','task_digest':M.digest(d),'program':pr,'value':R.encode(v)}
            vm=U.Meter(j['cap']-m.paid,deadline);z,_,_=A.verify(d,cert,j['cap']-m.paid,deadline,vm)
            if R.encode(z)!=R.encode(v):raise K.Invalid('training replay value')
            a.update(status='checked',fragment=F.fragment(proof),paid=m.paid+vm.paid,certificate=cert)
        except A.ERRORS as ex:a.update(status='unresolved',reason=str(ex)[:160],paid=m.paid)
        results.append(a)
    return results
def main():
    jobs=E.read(ROOT/'training/jobs.json');records=[]
    # Spawn isolated training processes with independent task budgets.
    # The driver passes only the training literal job descriptors.
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool:
        for rs in pool.map(worker,jobs):
            for r in rs:
                print(r['origin'],r['input'],r['status'],r['paid'],flush=True);records.append(r)
    groups={}
    for r in records:
        if r['status']!='checked':continue
        f=r['fragment'];key=(f['input'],tuple(f['ops']));g=groups.setdefault(key,dict(input=f['input'],ops=f['ops'],layouts=[],origins=[]))
        if r['origin'] not in g['origins']:g['origins'].append(r['origin'])
        for x in f['layouts']:
            if x not in g['layouts']:g['layouts'].append(x)
    # One independently replayed derivation is enough for a candidate
    # macro: soundness comes from rechecking every new instantiation,
    # not statistical confidence. Rank by distinct training origins.
    ranked=sorted(groups.values(),key=lambda g:(-len(g['origins']),g['input'],g['ops']))
    lib=[{k:g[k] for k in ('input','ops','layouts')} for g in ranked]
    E.dump(ROOT/'library.json',lib)
    E.dump(ROOT/'training_summary.json',dict(training_tasks=len(jobs),attempts=len(records),checked=sum(r['status']=='checked' for r in records),total_paid=sum(r['paid'] for r in records),methods=ranked,records=records))
if __name__=='__main__':main()
