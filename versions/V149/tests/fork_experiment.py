"""V137 frozen fork equivalence and cost-aware acquisition study."""
import hashlib,json
from pathlib import Path
from psolve import fork as F,decision as E,agenda as A,strategy as Q
from decision_experiment import make
from strategy_experiment import base
ROOT=Path('runs/v137_development')
FIXTURE=Path('tests/fixtures/v137_fork_experiment.json')
EXTENSION=Path('tests/fixtures/v137_single_trial_extension.json')

def load():
    f=json.loads(FIXTURE.read_text());g,_=base(json.loads(Path(f['base_fixture']).read_text()))
    prior=json.loads(Path('runs/v135_development/selected_profile.json').read_text())
    parts=tuple(tuple(make(n,x) for n in f['families'] for x in f['partitions'][p]) for p in ('train','validation','transfer'))
    return f,g,prior,parts

def historical():
    old=json.loads(Path('runs/v136_development/decision_experiment.json').read_text())
    later=json.loads(Path('runs/v136_development/later_experiment.json').read_text())
    return old['report']['pairs']+[r['pair'] for r in old['transfer']]+[r['pair'] for r in later['rows']]

def history_metrics(rows):
    return dict(captures=len(rows),reached=sum(r['snapshot'] is not None for r in rows),branches=sum(len(r['branches']) for r in rows),
        live_charged=sum(r['charged_probes'] for r in rows),prefix_replay_avoided=sum(r['prefix_replay_avoided'] for r in rows),
        captures_charged=sum(E.charge(r['original_counts']) for r in rows),
        fork_copy_work={k:sum(w[k] for r in rows for w in r['copy_work']) for k in ('heap_entries','distinct_states','bindings','historical_rows','proof_registers','index_entries')})

def main():
    f,g,p,(tr,val,fresh0)=load();lim=A.Limits(**f['limits']);q=E.Quota(**f['quota'])
    hashes=[hashlib.sha256(x.read_bytes()).hexdigest() for x in (FIXTURE,EXTENSION)]
    assert hashes[0]==(ROOT/'evaluation_freeze.txt').read_text().split()[0] and hashes[1]==(ROOT/'single_trial_freeze.txt').read_text().split()[0]
    assert tuple(f['candidates']+json.loads(EXTENSION.read_text())['additional_candidates'])==F.MODES and f['support']==F.SUPPORT
    Q.partitions(tr,val)
    # All 67 archived V136 capture attempts, including unreachable ones.
    old=historical();hist=[]
    for i,row in enumerate(old):
        cap=row['capture'];r=F.run(cap['descriptor'],q,'diagnostic',min_pop=cap.get('min_pop',E.MIN_POP))
        F.compare_historical(row,r);F.verify(r);hist.append(r)
    hm=history_metrics(hist);hm['replay_equivalent_charged']=hm['live_charged']+hm['prefix_replay_avoided']
    print('historical equality',json.dumps(hm),flush=True)
    training=[]
    for t in tr:
        d=E.probe_descriptor(t,g,p,lim);runs={m:F.run(d,q,m) for m in ('skip','always','trial')}
        for r in runs.values():F.verify(r)
        training.append(dict(task=t.to_data(),runs=runs))
        print('train',t.name,[(m,r['reason'],r['charged_probes']) for m,r in runs.items()],flush=True)
    always=F.fit(tr,[r['runs']['skip'] for r in training],[r['runs']['always'] for r in training])
    trial=F.fit(tr,[r['runs']['skip'] for r in training],[r['runs']['trial'] for r in training],'context_key')
    routes={'gated':F.admit(always),'gated_trial':F.admit(trial)}
    records=[]
    for m in F.MODES:
        rows=[F.run(E.probe_descriptor(t,g,p,lim),q,m,routes.get(m,())) for t in val]
        for r in rows:F.verify(r)
        r=dict(mode=m,routes=routes.get(m,[]),validation=rows,metrics=F.metrics(val,rows,lim));records.append(r)
        print('validation',m,len(r['routes']),r['metrics'],flush=True)
    selected=F.select_records(records);assert selected;print('selected',selected['name'],flush=True)
    fresh=fresh0+tuple(make(n,'FX') for n in f['additional_transfer']);Q.partitions(tr,val,fresh)
    ev=[]
    for t in fresh:
        d=E.probe_descriptor(t,g,p,lim)
        runs={m:F.run(d,q,m,routes.get(m,())) for m in F.MODES}
        for r in runs.values():F.verify(r)
        # Selection fixed using validation; selected is a reference, not
        # an extra execution/pilot charge.
        ev.append(dict(task=t.to_data(),runs=runs))
        print('transfer',t.name,[(m,r['reason'],r['charged_probes']) for m,r in runs.items()],flush=True)
    metrics={m:F.metrics(fresh,[r['runs'][m] for r in ev],lim) for m in F.MODES}
    out=dict(fixture_sha256=hashes,history=hist,history_metrics=hm,training=training,tables=dict(always=always,trial=trial),routes=routes,
        records=records,selected=selected,transfer=ev,metrics=metrics)
    (ROOT/'fork_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'selected_policy.json').write_text(json.dumps(F.purchase_policy(g,p,q,selected['name'],routes.get(selected['name'],[])),indent=2))
    print('transfer metrics',json.dumps(metrics),flush=True)
if __name__=='__main__':main()
