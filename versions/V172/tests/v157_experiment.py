"""V157 actual task-population stress, independent references are post-check only."""
import itertools,json,time
from pathlib import Path
from psolve import proof_first as PF,terms as T,reasoning as R,compose_agenda as A,task_population as Q,lane_tasks as L
from v156_stress import source as cap_source,independent_lines,setup
ROOT=Path('runs/v157_development')
F=json.loads(Path('tests/fixtures/v157_proof_first.json').read_text())
def save(name,out):
    p=ROOT/(name+'.json');tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(out,indent=1,sort_keys=True)+'\n');tmp.replace(p)
def runtime(**kw):
    f,p,n,l=setup()
    config=dict(radius=F['variant_radius'],variant_cap=F['variant_cap'],stage_trials=F['stage_trials'],context_trials=F['context_trials'])
    config.update(kw)
    return PF.Runtime(f,l,p,n,**config)
def cube(kind):
    D=T.param('dimension');S,a,b,i=map(T.var,('S','a','b','i'))
    g=T.sequences(T.integers(0,1),D)
    # Finite nested universal avoids using a new graph primitive.
    distance_one=T.exists(i,T.integers(0,D-1),(a[i]!=b[i])&T.forall(T.var('j'),T.integers(0,D-1),(T.var('j')==i)|(a[T.var('j')]==b[T.var('j')])))
    if kind=='independent':
        return T.maximum(S,T.subsets(g),T.card(S),T.forall(a,S,T.forall(b,S,~distance_one)))
    if kind=='dominating':
        return T.minimum(S,T.subsets(g),T.card(S),T.forall(a,g,T.exists(b,S,(a==b)|distance_one)))
    if kind=='drift':
        # First coordinate singleton conflicts on all dimensions;
        # distinct conflicts become relevant only on larger instances.
        bad=((a==b)&(a[0]==0))|((D>2)&distance_one)
        return T.maximum(S,T.subsets(g),T.card(S),T.forall(a,S,T.forall(b,S,~bad)))
    raise ValueError(kind)
def deadline():return time.monotonic_ns()+F['request_wall_seconds']*10**9
def solve(r,s,limit=None,quantum=None):
    limit=F['optimizer_nodes'] if limit is None else limit;quantum=min(limit,F['optimizer_quantum']) if quantum is None else quantum
    i=r.optimization_task(s,limit,quantum)
    rec=r.pop.records[i]
    phases=[];hold=None
    for steps in (2,32):
        if rec.status=='done':break
        r.pop.advance(min(r.pop.max_steps,r.pop.tick+steps),scope=(i,))
        phases.append(dict(status=rec.status,spent=rec.spent,public=R.encode(rec.public)))
        if rec.status=='pending':
            if hold is None:hold=rec.continuation
            else:assert hold is rec.continuation
    assert rec.status=='done',rec.result
    if hold is not None:assert hold is rec.continuation and hold.session.greedy_calls==1
    z=rec.result['solve']
    return dict(task=i,phases=phases,retained=hold is not None,solve=z)
def cert(r,s,tag):
    assert s.status=='represented'
    _,c,p,e=r.checked(s.proof);assert A.verify(c)
    save(tag+'_certificate',c)
    return c
def report(r,s,tag,elapsed,extra=None):
    z=dict(session=s.report(),wall_seconds=elapsed)
    if extra:z.update(extra)
    save(tag,z)
    print(tag,s.status,s.spent,[(a['name'],a['accepted']) for a in s.attempts],round(elapsed,3),flush=True)
    return z
def run(r,t,p,tag,trial_cap=None,transfer_cap=None):
    start=time.monotonic();s=r.request(t,p)
    cap=F['request_trial_cap'] if trial_cap is None else trial_cap
    proof=F['transfer_cap'] if transfer_cap is None else transfer_cap
    stop=s.advance(cap,proof,deadline())
    return s,stop,time.monotonic()-start
def independent_cube(kind,dimension):
    # Independent bitmask constraints on integer vertices, no engine input.
    n=1<<dimension
    if kind=='dominating':
        covers=[sum(1<<j for j in range(n) if (i^j).bit_count()<=1) for i in range(n)]
        return min(m.bit_count() for m in range(1<<n) if all(m&e for e in covers))
    edges=[(1<<i)|(1<<j) for i,j in itertools.combinations(range(n),2) if (i^j).bit_count()==1]
    if kind=='drift':edges+=[1<<i for i in range(n//2)]
    return max(m.bit_count() for m in range(1<<n) if not any(m&e==e for e in edges))
def main():
    r=runtime();t=cap_source();start=time.monotonic()
    s=r.request(t,{'N':3})
    first=s.advance(F['first_cap'],F['transfer_cap'],deadline());assert first=='trial_cutoff'
    scope=r.scopes[r.key(t,{'N':2})];assert scope.spent==F['first_cap']
    final=s.advance(F['stage_trials'],F['transfer_cap'],deadline());assert final=='represented'
    assert r.scopes[r.key(t,{'N':2})] is scope
    c=cert(r,s,'cold_cap3');assert R.decode(c['candidate_rows'])==frozenset(independent_lines(3)[1])
    report(r,s,'cold_cap3',time.monotonic()-start,dict(first_cutoff=first,retained_scope=True,solve=solve(r,s),support_match=True))
    # No pre-supplied program or smaller context. Warm scale and same
    # request exact-identity reuse use the actual newly acquired catalog.
    s4,stop,elapsed=run(r,t,{'N':4},'warm_cap4',0);assert stop=='represented' and s4.spent==0
    c4=cert(r,s4,'warm_cap4');assert R.decode(c4['candidate_rows'])==frozenset(independent_lines(4)[1])
    report(r,s4,'warm_cap4',elapsed,dict(support_match=True,solve=solve(r,s4,3000,3000)))
    again,stop,elapsed=run(r,t,{'N':4},'repeat_cap4',0);assert stop=='represented' and again.proof==s4.proof and not again.attempts[0]['paid']
    report(r,again,'repeat_cap4',elapsed)
    s5,stop,elapsed=run(r,t,{'N':5},'unsupported_cap5');assert stop=='unsupported' and s5.spent==0;report(r,s5,'unsupported_cap5',elapsed)
    # Small direct route, new actual runtime scope; same task/agenda logic.
    g=cube('independent')
    small,stop,elapsed=run(r,g,{'dimension':3},'direct_cube3');assert stop=='represented' and not small.attempts
    cert(r,small,'direct_cube3');report(r,small,'direct_cube3',elapsed,dict(solve=solve(r,small),independent_exact=independent_cube('independent',3)))
    # Held-out different parameter name and problem syntax, already-known
    # generic name is allowed to compete, but must prove target from scratch.
    big,stop,elapsed=run(r,g,{'dimension':4},'warm_cube4',0);assert stop=='represented'
    c=cert(r,big,'warm_cube4');truth=independent_cube('independent',4);opt=solve(r,big)
    assert opt['solve']['lower']<=truth<=opt['solve']['upper']
    report(r,big,'warm_cube4',elapsed,dict(independent_exact=truth,solve=opt))
    # Different quantifier/polarity interface: universal programs cannot
    # automatically pass as fiber programs. A genuinely fresh scope is needed.
    d=cube('dominating')
    dom,stop,elapsed=run(r,d,{'dimension':4},'cold_dom4');assert stop=='represented'
    c=cert(r,dom,'cold_dom4');truth=independent_cube('dominating',4);opt=solve(r,dom)
    assert opt['solve']['lower']<=truth<=opt['solve']['upper']
    report(r,dom,'cold_dom4',elapsed,dict(independent_exact=truth,solve=opt))
    # Deliberately seed a small valid but nonportable composition, through
    # a real existing transport task. It is NOT used on the primary test.
    drift=cube('drift');ctx=A.context(drift,{'dimension':2},r.limits['assignment_cap'])
    bad=('forall_family',('image_rows',('collect_rows','rows',('not_ordered_test','row_test')),('image_index','first','coordinate')),('exists_element',('not_element_test','member')))
    pid=r.pop.submit(L.proof_descriptor(L.sources([ctx]),bad));r.pop.step(pid)
    n=r.adopt(pid,True);assert r.pop.records[pid].public[1] is True
    start=time.monotonic();fail=r.request(drift,{'dimension':4})
    assert fail.advance(0,1,deadline())=='transfer_cutoff' and fail.attempts[0]['name']==n and not fail.attempts[0]['accepted']
    negative=fail.attempts[0]['proof']
    assert fail.advance(0,F['transfer_cap'],deadline())=='represented' and len(fail.attempts)>=2
    cert(r,fail,'rejected_then_checked');truth=independent_cube('drift',4);opt=solve(r,fail)
    assert opt['solve']['lower']<=truth<=opt['solve']['upper']
    report(r,fail,'rejected_then_checked',time.monotonic()-start,dict(independent_exact=truth,solve=opt,seed_proof=pid,negative_record=r.pop.records[negative].result))
    # Neither a completed rejected transport nor a positive foreign target
    # may authorize optimization.
    for tag,dep,source,env in [('negative',negative,drift,{'dimension':4}),('foreign',fail.proof,t,{'N':3})]:
        i=r.pop.submit(Q.descriptor('optimize',source,env,options={'limit':100,'quantum':100},deps=(dep,)))
        r.pop.step(i);assert r.pop.records[i].status=='failed'
        save('guard_'+tag,dict(task=i,result=r.pop.records[i].result))
    # Exhaustion is an explicit unresolved status, not false or infeasible.
    cold=runtime(variant_cap=1)
    none,stop,elapsed=run(cold,t,{'N':3},'no_training',0)
    assert stop=='bounded_unrepresented';report(cold,none,'no_training',elapsed)
    save('population',dict(events=r.pop.events,work=r.pop.work,records=len(r.pop.records),
                           scopes=[dict(key=k,cohort=R.encode(s.co),spent=s.spent,steps=s.steps,requests=s.proof_requests) for k,s in r.scopes.items()],
                           catalog=R.encode(tuple((e['name'],e['proof'],e['source'],e['env'],e['expanded'],e['preferred']) for e in r.catalog.values())),
                           objects=r.pop.report(),evidence=r.cap.store.report()))
    print('population',len(r.pop.records),r.pop.work,flush=True)
if __name__=='__main__':main()
