"""V170 frozen bounded root-prefix reachability test.
No policy refit or promotion. Exclusion pertains to the fixed inherited root
control law after a concrete replayed prefix, not arbitrary solvers.
"""
import itertools,json,random,time
from pathlib import Path
from collections import Counter
from psolve import (reachability as X,decision_relevance as I,trajectory_preferences as A,
    outcome_learning as O,preference_learning as L,costed_bounds as C,recursive_bounds as D,
    bound_composition as B,task_population as Q,projection as P)
from v163_experiment import Runtime
from v168_experiment import budget,check,rec,run as live
from v169_experiment import Survey,names,data as olddata
ROOT=Path('runs/v170_development')
PROTOCOL=dict(exposed=['grid7','random160','fresh169a','fresh169f'],
    fresh=['fresh170a','fresh170b','fresh170c','fresh170d','fresh170e','fresh170f','fresh170g','fresh170h'],
    transfer=['fresh170i','fresh170j','fresh170k','fresh170l'],
    new_cases={
        'fresh170a':(1701,38,.07,0),'fresh170b':(1702,48,.16,0),
        'fresh170c':(1703,60,.20,0),'fresh170d':(1704,68,.18,0),
        'fresh170e':(1705,36,.06,.012),'fresh170f':(1706,50,.08,.008),
        'fresh170g':(1707,58,.09,.012),'fresh170h':(1708,70,.04,.006),
        'fresh170i':(1709,42,.10,0),'fresh170j':(1710,53,.12,.009),
        'fresh170k':(1711,64,.17,0),'fresh170l':(1712,45,.045,.010)},
    horizon=192000,probe_cap=32000,max_menus=4,max_reference_menus=64,
    continuation='exact same V163 root prefix at standard horizon; no change to either frozen V168 name, no promotion, no counterfactual purchase',
    stop='actual disagreement witness; else abstract guard excluded; else four menus/whole next root action encumbered cap/first cover; or checked completion without disagreement. No partial action, no changed solver horizon.',
    scope='root provisional upper may increase; use descendant raw packing ceiling of unique live uncovered frontier, or n if uncertain. Future stronger cover caps branch estimates, see protocol proof. Only candidate guard shape lower-provisional<=cut with uniform sharing right key admitted.',
    control='independent full V163 reference after all prefix probes; verify exact observed witness and no false exclusion in full trace. Distinguish complete reference absence from universal exclusion. Transfer V166 standard/uniform and V166 extra allocated prefix cost (fresh only) over four new tasks, no learning or promotion.',
    limitation='meta T/packing wall and counts reported separately, prefix charge paid+reserve conservatively, external replay separate. No global reachability, G2, blind claim.')
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def data(case):
    if case not in PROTOCOL['new_cases']:return olddata(case)
    seed,n,p,q=PROTOCOL['new_cases'][case];rng=random.Random(seed);g=tuple(range(n))
    es=B.normalized(n,(sum(1<<i for i in vs) for arity,prob in [(2,p),(3,q)] for vs in itertools.combinations(g,arity) if rng.random()<prob))
    return g,es,None,None,0.0
class StopProbe(Exception):pass
class Probe(L.Controller):
    def __init__(self,rt,meta,ns,binding,edges,*args,**kw):
        super().__init__(rt,ns['V163'],*args,**kw);self.meta=meta;self.ns=ns;self.binding=binding;self.edges=edges
        self.frames=[];self.status='unresolved';self.reason='';self.meta_seconds=0.;self.fingerprint_bytes=0
        self.fingerprint_seconds=0.
    def stop(self,status,reason):
        self.status=status;self.reason=reason;raise StopProbe
    def decide(self,rows,context):
        if context['kind']!='joint_evidence':raise ValueError('probe crossed forbidden cover')
        t=time.monotonic();rows=L.validated_rows(rows,4,(2,));n=context['size']
        x=list(A.state(rows,context,self.paid(),self.remaining(),self.cost.work_cap))
        assert self.paid()+self.reserve<=PROTOCOL['probe_cap']
        t0=time.monotonic();sig,sz=O.fingerprint(self,rows,context,self.binding)
        self.fingerprint_seconds+=time.monotonic()-t0;self.fingerprint_bytes+=sz
        f=dict(index=len(self.decisions),signature=sig,bytes=sz,rows=[list(r) for r in rows],context=context,
            prefix_paid=self.paid(),remaining=self.remaining(),reserved=self.reserve,state=x,
            band=min(3,4*(self.cost.work_cap-self.remaining())//self.cost.work_cap),prefix_choices=[d['chosen'] for d in self.decisions])
        # No cover has been dispatched. A strict provisional upper below n
        # identifies the live uncovered root branch. If not, use trivial n.
        frontier=None
        if context['checked_upper']==n and context['provisional_upper']<n:
            branches=[r for r in self.pop.records.values() if r.spec[Q.KIND]=='evidence_lane' and dict(r.spec[Q.OPTIONS])['phase']=='branch' and r.continuation is not None]
            if len(branches)!=1:raise ValueError('ambiguous live uncovered frontier')
            s=branches[0].continuation[0]
            assert getattr(s,'bound',None) is None and s.snapshot()['upper']==context['provisional_upper']
            assert s.edges==self.edges
            frontier=X.frontier_ceiling(n,self.edges,s.best,[q[3] for q in s.heap],context['provisional_upper'])
            f['heap']=[[q[3],-q[0]] for q in s.heap]
            f['snapshot']=s.snapshot()
            ceiling=frontier['ceiling']
        else:ceiling=n
        f['envelope']=frontier if frontier else dict(kind='trivial_n',ceiling=n)
        f['abstract']=X.guard_possible(self.meta,self.ns['candidate'],self.ns['uniform'],x[1],ceiling)
        f['inspection']=I.inspect(self.meta,self.ns['candidate'],self.ns['uniform'],self.ns['V163'],f)
        self.frames.append(f);self.meta_seconds+=time.monotonic()-t
        if f['inspection']['disagreement']:
            assert f['abstract']['possible'];self.stop('witnessed','actual_distinct_dispatch')
        if not f['abstract']['possible']:self.stop('excluded','sound_descendant_envelope')
        if len(self.frames)>=PROTOCOL['max_menus']:self.stop('unresolved','menu_cap')
        # Check inherited prescribed dispatch without adding a decision to
        # solver population before deciding if the action may execute.
        _,i=L.choose(self.meta,self.ns['V163'],rows);f['planned']=i
        if i>=0:self.stop('unresolved','cover_boundary')
        cost=next(r[2] for r in rows if r[0]==i)
        if self.paid()+self.reserve+cost>PROTOCOL['probe_cap']:self.stop('unresolved','encumbered_cap')
        j=L.Controller.decide(self,rows,context);assert j==i
        f['dispatched']=j;return j

def record(case,c,rt,cert,sec,meta=None):
    d=data(case);v=vs=None;replay=0
    if cert is not None:
        v,vs=check('root',d,cert);replay=C.metrics({},v['replay']);assert not c.reserve
    assert 0<=c.paid()<=PROTOCOL['horizon'] and c.remaining()>=0
    for x in c.decisions:assert rt.pop.records[x['task']].status=='done'
    z=dict(case=case,cap=PROTOCOL['horizon'],paid=c.paid(),reserved=c.reserve,charged=c.paid()+c.reserve,
        seconds=sec,verify_seconds=vs,external_replay_proxy=replay,verified=v,certificate=cert,
        stats=c.stats(),decisions=len(c.decisions),nodes=c.usage['search_nodes'],
        fingerprint_bytes=c.fingerprint_bytes,fingerprint_seconds=c.fingerprint_seconds,
        population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu)
    if meta is not None:
        z.update(status=c.status,reason=c.reason,frames=c.frames,meta_seconds=c.meta_seconds,meta_events=meta.pop.events,
            meta_transitions=meta.pop.tick,meta_work=meta.pop.work,meta_cpu_ns=meta.pop.cpu)
    else:z.update(checkpoints=c.checkpoints,omitted=c.omitted)
    return z
def probe(case,ns):
    d=data(case);cap=PROTOCOL['horizon'];b=budget(cap);n=len(d[0])
    assert 64*n+len(d[1])+2*32*32<=PROTOCOL['probe_cap'] # mandatory initial preflight
    rt,meta=Runtime(),Runtime()
    binding=Q.digest((d[0],d[1],tuple(sorted(vars(b).items())),cap,ns['V163']['name']))
    c=Probe(rt,meta,ns,binding,d[1],b,C.Cost(cap));cert=None;t=time.monotonic()
    try:
        cert=D.drain(c.optimize(d[0],d[1],b.search_nodes))
        c.status='completed_no_disagreement';c.reason='checked_end_of_fixed_trajectory'
    except StopProbe:pass
    z=record(case,c,rt,cert,time.monotonic()-t,meta)
    assert z['charged']<=PROTOCOL['probe_cap']
    print('PROBE',case,z['status'],z['reason'],'charged',z['charged'],'menus',len(z['frames']),flush=True);return z
def reference(case,ns):
    d=data(case);cap=PROTOCOL['horizon'];rt=Runtime();b=budget(cap)
    binding=Q.digest((d[0],d[1],tuple(sorted(vars(b).items())),cap,ns['V163']['name']))
    c=Survey(rt,ns['V163'],binding,b,C.Cost(cap))
    t=time.monotonic();cert=D.drain(c.optimize(d[0],d[1],b.search_nodes));z=record(case,c,rt,cert,time.monotonic()-t)
    # use the full nontrivial menus on an independent actual V163 trajectory
    meta=Runtime();t=time.monotonic();ins=[I.inspect(meta,ns['candidate'],ns['uniform'],ns['V163'],f) for f in z['checkpoints']]
    z.update(inspections=ins,meta_seconds=time.monotonic()-t,meta_transitions=meta.pop.tick,meta_events=meta.pop.events,meta_work=meta.pop.work,meta_cpu_ns=meta.pop.cpu)
    print('REFERENCE',case,'paid',z['paid'],'menus',len(ins),'disagree',sum(q['disagreement'] for q in ins),flush=True);return z
def main():
    save('protocol',PROTOCOL);ns=names();X.requirement(ns['candidate'],ns['uniform'])
    for p in ('candidate','uniform'):save(p+'_policy',ns[p])
    cases=PROTOCOL['exposed']+PROTOCOL['fresh'];probes={};refs={}
    for case in cases:
        z=probe(case,ns);save(case+'_probe',z);probes[case]=z
    for case in cases:
        z=reference(case,ns);save(case+'_reference',z);refs[case]=z
    results={}
    for case in cases:
        p,r=probes[case],refs[case]
        assert not r['omitted']
        q={f['index']:f for f in r['checkpoints']}
        for f in p['frames']:
            if len(f['rows'])>1:
                assert q[f['index']]['signature']==f['signature']
        hits=[x['index'] for x in r['inspections'] if x['disagreement']]
        if p['status']=='excluded':assert not any(i>=p['frames'][-1]['index'] for i in hits)
        if p['status']=='witnessed':assert p['frames'][-1]['index'] in hits
        if p['status']=='completed_no_disagreement':assert not hits and p['certificate']==r['certificate']
        results[case]=dict(status=p['status'],reason=p['reason'],probe_paid=p['paid'],probe_reserved=p['reserved'],probe_charged=p['charged'],
            probe_seconds=p['seconds'],probe_meta_seconds=p['meta_seconds'],probe_meta_transitions=p['meta_transitions'],
            probe_fingerprint_bytes=p['fingerprint_bytes'],probe_menus=len(p['frames']),
            probe_gap=None if not p['frames'] else p['frames'][-1]['state'][3]-p['frames'][-1]['state'][1],
            final_envelope_gap=None if not p['frames'] else p['frames'][-1]['abstract']['ceiling']-p['frames'][-1]['abstract']['lower'],
            reference_paid=r['paid'],reference_seconds=r['seconds'],reference_external_replay=r['external_replay_proxy'],
            reference_menus=len(r['checkpoints']),reference_hits=hits,reference_bound=r['verified'],reference_meta_seconds=r['meta_seconds'])
    # No policy deployment: matched fresh-only allocated probe cap control.
    extra=PROTOCOL['probe_cap']*len(PROTOCOL['fresh']);cases=PROTOCOL['transfer'];per,rem=divmod(extra,len(cases))
    transfer={}
    for j,case in enumerate(cases):
        transfer[case]={}
        for arm in ('uniform','V166','extra_budget_V166'):
            cap=PROTOCOL['horizon']+(per+(j<rem) if arm=='extra_budget_V166' else 0)
            nm=ns['uniform'] if arm=='uniform' else ns['V166']
            z=live(case,arm,nm,ns['V163'],ns['V166'],data(case),cap);save(case+'_'+arm,z);transfer[case][arm]=rec(z)
    s=dict(results=results,transfer=transfer,extra_allocated=extra);save('summary',s)
    print('COMPLETE',Counter(p['status'] for p in probes.values()),flush=True)
if __name__=='__main__':main()
