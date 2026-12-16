"""Exposed, supplied mechanical fixtures only. Not primary discovery.
All fixture proofs explicitly constructed here and independently replayed.
They are never placed in the worker input, source or runtime library.
"""
import json,os,subprocess,sys,tempfile,time
from pathlib import Path
from fractions import Fraction
from psolve import base_objects as O,proof_rules as Q,syntax_growth as G,program_learning as L,programs as P,elementary as E,learned_dispatch as V,contextual as C,terms as T,reasoning as R,base_engine as B,discovery as D,curriculum as CU
from psolve.finite_map import FrozenMap
from psolve.structural_runtime import RuntimeArena
from psolve.residual_unified import Meter
from psolve.program_kernel import Invalid
root=Path(__file__).resolve().parents[1]
results={}
def check(n,v):
    results[n]=bool(v)
    if not v:raise AssertionError(n)
def reject(n,fn):
    try:fn()
    except (Invalid,ValueError,V.Mismatch):check(n,True)
    else:check(n,False)
def run():
    m=Meter(10000000,time.monotonic()+100);a=RuntimeArena(m)
    def c(n):return Q.const(a,n)
    def add(x,y):return a.call('term/add',x,y)
    def eq(n):return a.call('term/eq',c(n),c(n))
    true=c(True);leaf=Q.proof(a,true,'truth',(),())
    def equality(n):return Q.proof(a,eq(n),'elementary-replace',(a.seq(),true),(leaf,))
    dom=a.call('term/dom_integers',c(0),c(10))
    def member(x):return a.call('term/member',x,dom)
    def le(x,y):return a.call('term/le',c(x),c(y))
    def inequality(x,y):return Q.proof(a,le(x,y),'elementary-replace',(a.seq(),true),(leaf,))
    def literal_member(n):
        return Q.proof(a,member(c(n)),'integer-member',(),(inequality(0,n),inequality(n,10)))
    # Two explicit fixture witness syntax/steps; numbers below are fixture
    # assertions, not computed or supplied to the discovery worker.
    def nested_member(first,inner,total):
        t=add(add(c(first),c(1)),c(1))
        lower=member(add(c(inner),c(1)))
        p=Q.proof(a,lower,'elementary-replace',(a.datum((0,)),c(total)),(literal_member(total),))
        return Q.proof(a,member(t),'elementary-replace',(a.datum((0,0)),c(inner)),(p,))
    p0,p1=nested_member(0,1,2),nested_member(1,2,3)
    for p in (p0,p1):Q.replay(a,m,p.args[0],p)
    fm=FrozenMap((('a',3),('b',4)))
    b=a.datum(fm)
    check('latest_finite_map_exact_codec',a.value(a.unpack(a.pack(b)))==fm and a.unpack(a.pack(b)) is b)
    check('exact_arithmetic',E.step('div',(1,3),m)==Fraction(1,3))
    reject('denied_math_helper',lambda:E.step('gcd',(6,9),m))
    # Conditional proof context: old V116 explicit membership and conjunction
    # elimination, not supplied to or used by the cold primary worker.
    x=T.var('x');d=T.integers(0,10);u=T.Node('forall',x,d,T.Node('and',T.Node('le',T.wrap(0),x),T.Node('le',x,T.wrap(10))))
    mem=T.member(T.wrap(2),d);ctx=C.FactContext((u,mem))
    steps=(C.Step('instantiate_one',0,(T.wrap(2),),(0,1)),C.Step('conjunct',2,(0,),(2,)))
    proof=C.Program(ctx,steps,3)
    check('linked_conditional_context_replay',R.same(proof.run(),T.Node('le',T.wrap(0),T.wrap(2))))
    reject('missing_assumption_rejected',lambda:C.Program(C.FactContext((u,)),steps,2).run())
    space=C.ProofSpace(ctx)
    target=T.Node('le',T.wrap(0),T.wrap(2))
    ix=next(i for i,f in enumerate(space.facts) if R.same(f,target))
    check('actual_context_forward_search',R.same(space.program(ix).run(),target))
    check('context_does_not_invent_members',C.ProofSpace(C.FactContext((u,))).blocked_universals==1)
    # Exact V208 trace induction and live continuation execution.
    lib=L.Programs(a,m,64);check('initial_program_library_empty',not lib.entries)
    for p in (equality(2),equality(3),p0,p1):
        Q.replay(a,m,p.args[0],p);lib.observe(p)
    check('live_named_program_acquisition',len(lib.entries)>=2)
    check('learned_connected_cut',any(len(x.args[1].args[1].args)>2 for x in lib.entries))
    goals=lib.candidates(eq(4));check('acquired_match',bool(goals))
    did_request=False;did_replay=False
    for r in goals:
        state=lib.dispatch.start(eq(4),r)
        if state is None:continue
        try:
            for _ in range(20):
                action,v=lib.dispatch.advance(state)
                if action=='request':
                    did_request=True
                    # Explicit test premise only, verified earlier. No helper.
                    if v.args[2] is not true:break
                    action,v=lib.dispatch.fulfill(v,leaf)
                if action=='done':
                    check('new_goal_explicit_certificate',Q.replay(a,m,eq(4),v))
                    check('composed_register_replay',P.checked(a,m,v)>=2)
                    lib.record(r,True);did_replay=True;break
                if action!='continue':break
                state=v
        except Invalid:continue
    check('real_request_continuation',did_request)
    check('live_program_execution',did_replay)
    check('validated_structural_portfolio',any(lib.portfolios.values()))
    # The actual same active agenda, with its own explicitly exposed fixture
    # acquisitions, requests and proves a new child through B continuations.
    mission={'schema':'psolver-v185','kind':'evaluate','parameters':{},'term':'member((2+1)+1,integers(0,10))'}
    config=json.loads((root/'dev/config.json').read_text())
    en=D.Discovery(a,m,B.mission_task(a,mission),config);en.initialize()
    en.learn=lib
    while en.status=='searching':en.expand()
    check('integrated_dependency_dispatch',en.status=='certificate_candidate' and en.learned_hits>0)
    check('recursive_checked_dependency_request',any(x['status']=='acquired_program_request' for x in en.events))
    check('integrated_certificate_replay',Q.replay(a,m,en.root,en.certificate))
    # Denied host admission, checked even for an internally constructed row.
    r=lib.entries[0].args[0];n,h,gs,v=r.args
    forged=a.call('definition/capability',a.symbol('forged'),h,a.seq(a.call('goal/host',a.symbol('finite-domain-evaluation'),a.seq(),v)),v)
    reject('denied_host',lambda:lib.dispatch.admit(forged))
    reject('tampered_proof',lambda:Q.replay(a,m,eq(4),Q.proof(a,eq(4),'elementary-replace',(a.seq(),true),())))
    # Real grammar vocabulary expansion (not mere cost depth).
    g=G.Growth(a,m,eq(2),3,30000)
    check('initial_grammar_empty',not g.defs and g.stats()[1:]==(0,0,0))
    g.observe(p0);entry=g.observe(p1)
    check('named_definition_promoted',entry is not None and len(g.defs)==1)
    for _ in range(100):
        if g.next() is None:break
        if sum(g.used.values()):break
    check('acquired_definition_actually_invoked',sum(g.used.values())>0)
    check('new_vocabulary_candidate_has_origin',bool(g.origins))
    restored=G.Growth.restore(a,m,eq(2),3,30000,g.snapshot())
    check('grammar_cursor_resume',restored.next() is g.next())
    # This separate exposed session starts empty, learns from its own
    # concrete goals, then carries acquired structural objects into a new
    # task; it is not the independent cold primary worker or a transfer claim.
    cm=Meter(3000000,time.monotonic()+50);ca=RuntimeArena(cm)
    cur=CU.Curriculum(ca,cm,config)
    for source in ('member((0+1)+1,integers(0,10))','member((1+1)+1,integers(0,10))','member((2+1)+1,integers(0,10))'):
        session=cur.run({'schema':'psolver-v185','kind':'evaluate','parameters':{},'term':source})
        check('curriculum_explicit_replayed_tasks',session.status=='certificate_candidate')
    check('curriculum_cold_start',cur.history[0].events[0]['inherited_programs']==0 and cur.history[0].events[0]['inherited_definitions']==0)
    check('curriculum_real_program_transfer',cur.history[-1].events[0]['inherited_programs']>0 and cur.history[-1].learned_hits>0)
    check('curriculum_real_definition_transfer',cur.history[-1].events[0]['inherited_definitions']>0)
    # No external acquired library to worker; frozen exposed mechanics only.
    with tempfile.TemporaryDirectory(dir=root/'dev') as td:
        td=Path(td);cfg=root/'dev/config.json'
        mission={'schema':'psolver-v185','kind':'evaluate','parameters':{},'term':'exists(x,integers(0,10),x==1+1+1)'}
        data=td/'input.json';data.write_text(json.dumps(mission))
        def worker(directory,args=()):
            r=subprocess.run([sys.executable,'-B','-m','psolve.worker','--input',str(data),'--config',str(cfg),'--directory',str(td/directory),*args],capture_output=True,text=True)
            if r.returncode!=0:raise RuntimeError(r.stderr)
            return json.loads((td/directory/'result.json').read_text())
        cold=worker('cold');paused=worker('sliced',('--slice-expansions','100'));hot=worker('sliced',('--resume',))
        results['exposed_metrics']={k:cold.get(k) for k in ('status','reason','paid','replay_paid','search','counts')}
        check('exposed_composed_witness_proof_replayed',cold['status']=='certified_claim' and cold['verified'])
        check('pause_not_certified',paused['status']=='paused' and not paused['verified'])
        check('exact_resume',all(cold[k]==hot[k] for k in ('certificate','counts','paid','search','replay_paid')))
        check('exact_event_log',(td/'cold/events.jsonl').read_bytes()==(td/'sliced/events.jsonl').read_bytes())
        startup=json.loads((td/'cold/events.jsonl').read_text().splitlines()[0])['event']
        check('empty_start',startup['derived_library_size']==0 and startup['initial_grammar_definitions']==0 and startup['initial_prior_knowledge'] is False)
if __name__=='__main__':
    try:run()
    finally:print(json.dumps(results,indent=2,sort_keys=True))
