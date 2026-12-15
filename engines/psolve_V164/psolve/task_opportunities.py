"""V149: bounded objective mining over observed task histories.

No new term/proof operator. Generic equality classes and boundary runs
yield candidate input/output relations. Objective generation and the
admissible commit semantics remain explicit at this research boundary.
"""
from itertools import groupby
from collections import defaultdict
from hashlib import sha256
from . import task_names as N, task_population as Q, lane_tasks as L, reasoning as R, compose_agenda as A, terms as T

VIEWS=('class','leading','trailing')

def slices(z):
    """Actual proof request history with each administrative interval cost.
    Costs count all intervening population transitions including integration.
    A checking projection must match its exact next recorded proof."""
    facts={};seq=[];at=0;previous=None;out=[]
    for e in z['events']:
        if e['kind']=='transport':
            v=R.decode(e['public']);assert v[0]=='transport' and e['status']=='done'
            facts[e['id']]=v[1]
        elif e['kind']=='lane':
            if previous is not None:
                seq[-1]['transitions']=e['tick']-previous;previous=None
            pub=R.decode(e['public'])
            if pub[L.PHASE]=='checking':
                r=z['proofs'][at];at+=1
                assert Q.digest(pub[L.REQUEST])==r['task'] and r['new']==(r['task'] not in facts)
                outcome=all('certificate' in x for x in z['checked'][r['program']]['checks'])
                if r['task'] in facts:assert outcome is facts[r['task']]
                seq.append(dict(key=r['task'],known=tuple(sorted(facts.items())),outcome=outcome,new=r['new']))
                previous=e['tick']
            elif seq:out.append(seq);seq=[]
    assert at==len(z['proofs']) and previous is None and not seq
    return out

def frame(keys,known):
    mapping={}
    for key in keys:
        if key not in mapping:mapping[key]=len(mapping)
    for key,_ in known:
        if key not in mapping:mapping[key]=len(mapping)
    rows=tuple((p,mapping[k]) for p,k in enumerate(keys))
    facts=frozenset((mapping[k],v) for k,v in known);lookup=dict(facts)
    labels=tuple(lookup.get(k) for _,k in rows)
    return rows,facts,labels

def observations(seq,window):
    for j,r in enumerate(seq):
        tail=seq[j:j+window]
        yield frame([t['key'] for t in tail],r['known'])

def emitted_frames(events,window):
    """Generic emission history: class is terminal success or failure at
    time of submission, not a proof disposition. No invented dependencies."""
    known={}
    for e in events:
        if e['emitted']:
            keys=e['emitted']
            for j in range(len(keys)):yield frame(keys[j:j+window],tuple(sorted(known.items())))
        if e['status'] in ('done','failed'):known[e['id']]=e['status']=='done'

def classes(fr):
    """Induce group and anchored-run labels from observed categorical data.
    The labels are concrete grouped row identities, not program expressions."""
    rows,facts,labels=fr
    groups=defaultdict(list);runs=[]
    for label,rs in groupby(zip(labels,rows),key=lambda v:v[0]):
        segment=tuple(row for _,row in rs)
        groups[label].extend(segment);runs.append((label,segment))
    for flag in (False,True):
        selected={
            'class':tuple(groups[flag]),
            'leading':runs[0][1] if runs and runs[0][0] is flag else (),
            'trailing':runs[-1][1] if runs and runs[-1][0] is flag else ()
        }
        for view,target in selected.items():yield view,(frozenset(rows),facts,flag,frozenset(target))

def disjoint_savings(seq,window,min_prefix):
    """Nonoverlapping counterfactual on actual trace (not all suffixes).
    For existing *negative* commit adapter only, known at group start.
    At most two population transitions per grant (new query + integration).
    Excludes proof work, acquisition, query evaluation and host scanning.
    """
    j=0;saved=0;groups=0;rows=0;lengths=defaultdict(int)
    while j<len(seq):
        known=dict(seq[j]['known']);k=j
        while k<min(len(seq),j+window) and known.get(seq[k]['key']) is False:
            assert not seq[k]['new'] and seq[k]['outcome'] is False
            k+=1
        n=k-j
        if n>=min_prefix:
            actual=sum(t['transitions'] for t in seq[j:k])
            assert actual>=n
            saved+=actual-2;groups+=1;rows+=n;lengths[n]+=1;j=k
        else:j+=1
    return dict(savings=saved,groups=groups,rows=rows,lengths=dict(lengths))

def samples(examples,cap):
    buckets=defaultdict(list)
    for x in examples:
        k=(x[2],0 if not x[3] else 2 if x[3]==x[0] else 1)
        buckets[k].append(x)
    for b in buckets.values():b.sort(key=lambda x:sha256(A.canonical(R.encode(x)).encode()).hexdigest())
    out=[]
    while len(out)<cap and any(buckets.values()):
        for k in sorted(buckets):
            if buckets[k] and len(out)<cap:out.append(buckets[k].pop(0))
    return out

def query(record):
    """A one-operation discovery is already primitive at this vocabulary;
    do not inflate registry with a cosmetic name."""
    if record['name'] is not None:return N.named_query(record['name'])
    if record['search']['expression'] is None:raise ValueError('unlearned objective')
    return N.compile_expr(R.decode(record['search']['expression']))

def rank_economics(profile,calibration,acquisition_ns,horizons):
    """A transparent forecast, not a theorem of CPU savings.
    Historic paired measured graph CPU per reduced event; extrapolate
    from actual non-overlapping event savings over observed exposures.
    No family identifier used at runtime. Avoid assuming free learning."""
    a,b=calibration;delta_events=len(a['events'])-len(b['events'])
    delta_cpu=a['graph_cpu_ns']-b['graph_cpu_ns']
    rate=max(0,delta_cpu//delta_events) if delta_events>0 else 0
    potential=sum(x['savings'] for x in profile.values());exposures=len(profile)
    expected=potential*rate//max(exposures,1)
    return dict(historical_delta_events=delta_events,historical_delta_cpu_ns=delta_cpu,ns_per_saved_event=rate,
                estimated_ns_per_workload=expected,exposures=exposures,observed_potential_events=potential,
                acquisition_cpu_ns=acquisition_ns,
                break_even_workloads=(acquisition_ns+expected-1)//expected if expected else None,
                horizon_estimates=[dict(horizon=h,net_cpu_ns=h*expected-acquisition_ns,admit=h*expected>acquisition_ns) for h in horizons])
