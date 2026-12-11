"""Reproduce V5 audit and post-hoc diagnostics, standard library only.
Run from any directory. Frozen experiment in ./frozen/ with uploaded logs.
No model inference, no hidden reference used by the peeling algorithm.
"""
import sys,json,math,time,hashlib
from pathlib import Path
from collections import Counter,defaultdict,deque
ROOT=Path(__file__).resolve().parent
FROZEN=ROOT/'frozen'
sys.path.insert(0,str(FROZEN))
from analyse import analyse
from v5 import protocol,full_search
from engine import Engine,dictionary,verify,term,apply

def peel(t):
    """Remove a column if an uncancelled row has exactly one surviving column.
    A homogeneous parity constraint then forces that column's coefficient to zero.
    Construct full residual matrix first: no budget or speed advantage claimed.
    """
    start=time.perf_counter_ns(); st=Engine(t)
    cols={m:st.signature(m) for m in dictionary(t)}
    original=defaultdict(set)
    for m,signature in cols.items():
        for r in signature:original[r].add(m)
    rows={r:set(s) for r,s in original.items()}
    pending=deque(sorted(r for r,s in rows.items() if len(s)==1));live=set(cols);proof=[]
    while pending:
        r=pending.popleft()
        if len(rows[r])!=1:continue
        m=next(iter(rows[r]));live.remove(m);proof.append((r,m))
        for z in sorted(cols[m]):
            rows[z].remove(m)
            if len(rows[z])==1:pending.append(z)
    # Recheck each forced-zero certificate independently of mutable row sets.
    removed=set()
    for r,m in proof:
        assert original[r]-removed=={m}
        removed.add(m)
    assert live==set(cols)-removed and all(len(s)!=1 for s in rows.values())
    for m in sorted(live):st.add(m,detail=False)
    assert all(verify(t,x,False) for x in st.lemmas)
    return dict(dictionary_size=len(cols),residual_rows=len(rows),forced_zero=len(proof),survivors=sorted(live),nullity=len(st.lemmas),kernel_basis=st.lemmas,certificate=st.certificate,wall_ns=time.perf_counter_ns()-start)

def main():
    analyse() # frozen replay, manifest, summary, solver and reference checks
    pr=protocol();ts={t['id']:t for t in pr['tasks']}; rows=[json.loads(x) for x in (FROZEN/'v5_local_generations.jsonl').read_text().splitlines()]
    base=json.loads((FROZEN/'v5_analysis.json').read_text());solver=json.loads((FROZEN/'v5_local_solver.json').read_text())
    all_full=[];kernels={};peels={}
    for t in ts.values():
        st=Engine(t)
        for m in dictionary(t):st.add(m,detail=False)
        assert st.columns-len(st.basis)==len(st.lemmas)==1
        assert verify(t,st.lemmas[0],False)
        kernels[t['id']]=dict(dictionary_size=st.columns,rank=len(st.basis),nullity=st.columns-len(st.basis),kernel_basis=st.lemmas,certificate=st.certificate)
        peels[t['id']]=peel(t);assert peels[t['id']]['kernel_basis']==st.lemmas
        for order in ('degree','structural'):
            x=full_search(t,pr,order);y=next(y for y in solver['full'] if y['task']==t['id'] and y['order']==order)
            assert {k:v for k,v in x.items() if k!='wall_ns'}=={k:v for k,v in y.items() if k!='wall_ns'}
            all_full.append(x)
    out={};per_run=[]
    for a in 'ABCDE':
        rr=[x for x in rows if x['arm']==a];deg=Counter(m.bit_count() for x in rr for m in x['proposals']);gaps=[];changed=queries=0
        for x in rr:
            n=ts[x['task']]['n'];support=set(kernels[x['task']]['kernel_basis'][0]);p=set(x['proposals'])
            per_run.append(dict(task=x['task'],arm=a,proposals=[term(m) for m in x['proposals']],support_recall=len(p&support)/len(support),missing=[term(m) for m in sorted(support-p)],status=x['status']))
            for y in x['trace']:
                z=y['raw'];choices=y['allowed']
                if z is None:continue
                queries+=1;changed+=max(choices,key=lambda i:z[i])!=max(choices,key=lambda i:y['scores'][i])
                if y['action']==n and y['prefix'].bit_count()<ts[x['task']]['degree'] and len(choices)>1:
                    gaps.append(z[n]-max(z[i] for i in choices if i!=n))
        out[a]=dict(degree_counts=dict(deg),alphabetical_first_16=sum(x['proposals']==[1<<i for i in range(16)] for x in rr),stop_with_extension=len(gaps),stop_raw_argmax=sum(g>0 for g in gaps),mean_stop_logit_gap=sum(gaps)/len(gaps),queries=queries,prior_argmax_changes=changed)
    result=dict(frozen_analysis=base,diagnostics=out,per_run=per_run,full_dictionary_kernels=kernels,posthoc_peeling=peels,full_search_replayed=len(all_full),total_model_wall_ns=sum(x['wall_ns'] for x in rows),total_engine_ns=sum(x['engine_ns'] for x in rows),uploaded_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in FROZEN.glob('v5_local_*')})
    (ROOT/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS: 35 model, 427 planner, 14 full-search replays; seven full kernels and peeling certificates verified')
if __name__=='__main__':main()
