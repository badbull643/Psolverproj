"""End-to-end challenge: literal symbolic terms only; no target proof or expected optimum.
Unmodified V161 engine. Same fresh PF runtime used for learned representation and
cost-aware optimizer. Independent certificate replay + literal witness check.
"""
import json,time,hashlib
from pathlib import Path
from psolve import (
    terms as T, reasoning as R, projection as P, compose_agenda as A,
    bound_composition as B, recursive_bounds as D, costed_bounds as C,
    resumable_optimization as O)
from v157_experiment import runtime

ROOT=Path('runs/end_to_end_challenge')
def save(name,z):
    p=ROOT/(name+'.json');q=p.with_suffix('.tmp')
    q.write_text(json.dumps(z,indent=1,sort_keys=True)+'\n');q.replace(p)
def grid():
    N=T.param('N');S,a,b,c=map(T.var,('S','a','b','c'))
    G=T.sequences(T.integers(0,N-1),2)
    distinct=(a!=b)&(a!=c)&(b!=c)
    # Determinant condition, no special collinearity or graph operation.
    collinear=((b[0]-a[0])*(c[1]-a[1])==(b[1]-a[1])*(c[0]-a[0]))
    return T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,~(distinct&collinear)))))
def interval():
    N=T.param('N');S,a,b,c=map(T.var,('S','a','b','c'))
    G=T.integers(0,N-1)
    bad=(a!=b)&(a!=c)&(b!=c)&(a+c==2*b)
    return T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,~bad))))
def cap():
    N=T.param('N');S,a,b,c,i=map(T.var,('S','a','b','c','i'))
    G=T.sequences(T.integers(0,2),N)
    bad=(a!=b)&(a!=c)&(b!=c)&T.forall(i,T.integers(0,N-1),(a[i]+b[i]+c[i])%3==0)
    return T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,~bad))))
def cases():
    return (('grid6',grid(),{'N':6}),('interval29',interval(),{'N':29}),('cap3',cap(),{'N':3}))
# Fixed before executing. No expected optimum or problem-specific proof in config.
PROTOCOL=dict(representation_trial_cap=6144,transfer_cap=16,representation_wall_seconds=75,
              variant_radius=64,variant_cap=64,projection_assignment_cap=600000,
              branch_total_cap=112000,root_node_cap=100000,work_proxy_cap=8000000,
              baseline_node_caps=[3000,100000],baseline_wall_seconds=35,
              work_node_weight=32,pilot_nodes=128)
def minimize(n,es):
    out=[]
    for e in B.normalized(n,es):
        if not any(x&e==x for x in out):out.append(e)
    return tuple(out)
def from_transport(t,p,cert):
    if not A.verify(cert) or not R.same(R.decode(cert['source']),t) or cert['parameters']!=p or tuple(cert['signature'])!=('forall','exists',False):
        raise ValueError('nonmatching exact avoidance transport')
    g=B.source_ground(t,p);ix={v:i for i,v in enumerate(g)}
    rows=R.decode(cert['candidate_rows'])
    if any(not row or not row<=frozenset(g) for row in rows):raise ValueError('invalid support from transport')
    es=B.normalized(len(g),(sum(1<<ix[v] for v in row) for row in rows))
    return g,es
def independently_check(t,p,route,representation,root,nodes,witness,reported):
    """Whole exported chain: binding, original equivalence, exact graph,
    proof DAG, original witness. Fresh verifier never borrows checked cache."""
    if route=='synthesized_transport':
        g,es=from_transport(t,p,representation)
        # Independent generic exact traversal of original literal predicate.
        literal=P.projection(P.descriptor(t,p),PROTOCOL['projection_assignment_cap'])
        assert literal['complete'] and P.check_projection(literal,True)
        assert R.decode(literal['ground'])==g
        assert minimize(len(g),es)==minimize(len(g),(r['mask'] for r in literal['conflicts']))
    else:
        literal=representation
        assert literal['descriptor']==P.descriptor(t,p) and literal['complete'] and P.check_projection(literal,True)
        g=R.decode(literal['ground']);es=B.normalized(len(g),(r['mask'] for r in literal['conflicts']))
    n=nodes[root]
    assert n['size']==len(g) and B.normalized(len(g),n['edges'])==es
    checker=D.Verifier();upper=checker.check(root,nodes)
    assert witness<=frozenset(g) and T.fast(t.args[-1])(dict(p,**{t.args[0].args[0]:witness}))
    assert upper==reported['upper'] and len(witness)==reported['lower'] and len(witness)<=upper
    return dict(upper=upper,lower=len(witness),exact=upper==len(witness),verified_replay=dict(checker.usage),
                literal_assignments=literal['assignments_total'],minimal_conflicts=len(minimize(len(g),es))),literal
def baseline(n,es):
    # Only AFTER the autonomous answer; never informs its policy.
    start=time.monotonic();s=O.MaximumSession(n,es,32,0);out=[]
    for cap in PROTOCOL['baseline_node_caps']:
        z=s.advance(cap,time.monotonic_ns()+PROTOCOL['baseline_wall_seconds']*10**9)
        out.append(dict(cap=cap,actual=z['expanded'],lower=z['relaxation_lower'],upper=z['upper'],stop=s.stop,
                        seconds=time.monotonic()-start))
        if z['proved_relaxation'] or s.stop=='wall_cutoff':break
    return out
def solve(label,t,p):
    start=time.monotonic()
    # Empty target proof catalog and exact local catalog; original generic
    # V155 learned procedure library retained as part of engine capabilities.
    r=runtime(radius=PROTOCOL['variant_radius'],variant_cap=PROTOCOL['variant_cap'])
    assert not r.catalog
    s=r.request(t,p);rs=time.monotonic()
    stop=s.advance(PROTOCOL['representation_trial_cap'],PROTOCOL['transfer_cap'],
                   time.monotonic_ns()+PROTOCOL['representation_wall_seconds']*10**9)
    rep_time=time.monotonic()-rs;save(label+'_representation_run',s.report())
    print(label,'representation',s.status,stop,s.spent,round(rep_time,2),flush=True)
    if s.status=='represented':
        _,rep,_,_=r.checked(s.proof);g,es=from_transport(t,p,rep);route='synthesized_transport'
    else:
        # Predetermined existing generic fallback, not hand-supplied data.
        rep=P.projection(P.descriptor(t,p),PROTOCOL['projection_assignment_cap'])
        if not rep['complete'] or not P.check_projection(rep,True):
            save(label+'_result',dict(status='unrepresented',stop=stop));return
        g=R.decode(rep['ground']);es=B.normalized(len(g),(x['mask'] for x in rep['conflicts']));route='generic_projection_fallback'
    save(label+'_representation_certificate',rep)
    # The same actual task population now executes cost-aware acquisitions.
    c=C.Controller(r,D.Budget(search_nodes=PROTOCOL['branch_total_cap']),
                   C.Cost(PROTOCOL['work_proxy_cap'],PROTOCOL['work_node_weight'],PROTOCOL['pilot_nodes']))
    opt_start=time.monotonic()
    job=D.drain(c.solve(g,es,PROTOCOL['root_node_cap']))
    if job is None:raise ValueError('no root proof')
    name=job[1];node=c.nodes[name];q=node['result']
    # Existing generic greedy fallback if the engine returned cover-only.
    best=q['best_mask'] if 'best_mask' in q else P._greedy(len(g),es,32,0)
    witness=frozenset(v for i,v in enumerate(g) if best>>i&1)
    reported=dict(lower=len(witness),upper=q['upper'])
    opt_time=time.monotonic()-opt_start
    print(label,'optimized',reported,c.paid(),round(opt_time,2),flush=True)
    check_start=time.monotonic();check,literal=independently_check(t,p,route,rep,name,c.nodes,witness,reported)
    check_time=time.monotonic()-check_start
    save(label+'_literal_projection',literal)
    save(label+'_dag',dict(root=name,nodes=c.nodes))
    save(label+'_population',dict(events=r.pop.events,work=r.pop.work))
    z=dict(label=label,source=P.descriptor(t,p),route=route,representation_trials=s.spent,representation_seconds=rep_time,
           proof_task=s.proof,ground=len(g),nominal_subsets=2**len(g),conflicts=len(es),result=reported,witness=R.encode(witness),
           verified=check,optimization_seconds=opt_time,independent_verification_seconds=check_time,
           total_end_to_end_seconds=time.monotonic()-start,stats=c.stats(),root=name)
    # Save completed mathematical proof before expensive comparison.
    save(label+'_result',z)
    print(label,'verified',reported,'exact',check['exact'],'end-to-end',round(z['total_end_to_end_seconds'],2),flush=True)
    z['direct_baseline_afterwards']=baseline(len(g),es)
    save(label+'_result',z)
    print(label,'baseline',z['direct_baseline_afterwards'],flush=True)
def main():
    save('protocol',dict(config=PROTOCOL,targets=[dict(label=l,descriptor=P.descriptor(t,p)) for l,t,p in cases()],
                        isolation='fresh runtime and empty target/local catalogs per case; original generic learned procedure library retained',
                        post_checks='fresh proof replay, literal witness, separate exact projection crosscheck, direct baseline after result'))
    for l,t,p in cases():solve(l,t,p)
if __name__=='__main__':main()
