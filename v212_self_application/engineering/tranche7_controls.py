"""Exposed task-composition wiring and exact joint proof reuse controls."""
import unittest
from tranche5_controls import CONFIG5,arena,until,has,T,C,D,O,Invalid
from tranche2_controls import finish
from tranche6_controls import exact_resume,alternate,comparison,events
from psolve import task_composition as F,proof_rules as Q
from psolve.structural_runtime import RuntimeArena
from psolve.residual_unified import Meter
import time

# Actual discovery of basic proof dependencies. No source trace, fragment
# definition, mathematical proof or answer is loaded into the worker.
EXPRESSION='((0 == 0) and (0 == 0)) and ((1 == 1) and (1 == 1)) and ((2 == 2) and (2 == 2)) and ((0 == 0) and (1 == 1)) and ((1 == 1) and (2 == 2)) and ((2 == 2) and (0 == 0))'

def fragment_fixture():
    a,m=arena();z=T.wrap(0);o=T.wrap(1);tw=T.wrap(2)
    p=(z==0);q=(o==1);r=(tw==2)
    g=T.And(T.And(p,p),T.And(q,q),T.And(r,r),T.And(p,q),T.And(q,r),T.And(r,p))
    e=D.Discovery(a,m,C.task(a,a.term(g)),CONFIG5);e.initialize();return e

def probe_rows(e):return [r for rows in e.fragments.probes.values() for r in rows]

def bundle_control(e):
    # Identical overlapping requested proof DAG; construct fresh arenas
    # with identical cache condition and independent meters for verification.
    a=e.a;a.m=None;root=e.root_task;p=e.certificate
    request=a.seq(a.seq(root,p),a.seq(root,p));wire=a.pack(request);a.m=e.m
    rows=[]
    for mode in ('ordinary','joint'):
        b=RuntimeArena(None);reqs=tuple(row.args for row in b.unpack(wire).args)
        m=Meter(4_000_000,time.monotonic()+20);b.m=m
        if mode=='ordinary':
            for t,proof in reqs:C.replay(b,m,t,proof)
        else:C.replay_bundle(b,m,reqs)
        rows.append(dict(mode=mode,paid=m.paid,local_checks=m.count['local_rule_check'],
                         bundle_nodes=m.count['scoped_bundle_node'],bundle_hits=m.count['scoped_bundle_hit']))
    return rows

class FragmentControls(unittest.TestCase):
    def test_empty_start_then_live_names_and_factored_grants(self):
        e=fragment_fixture();a=e.a
        self.assertFalse(e.fragments.names);self.assertFalse(e.fragments.sources)
        self.assertFalse(e.learn.entries);self.assertFalse(e.growth.defs)
        finish(e);Q.replay(a,e.m,e.root,e.certificate)
        self.assertEqual(len(e.fragments.names),2)
        self.assertEqual(len(probe_rows(e)),2)
        self.assertEqual({(r['positions'],r['unique']) for r in events(e,'task_fragment_applied')},{(2,1),(2,2)})
        for key,definition in e.fragments.names.items():
            name,body,indexes,prior=F.definition_parts(a,definition)
            self.assertEqual(key,indexes)
            src0,src1=definition.args[1:]
            j0,p0,edge0,t0,r0,_=F.source_parts(a,src0);j1,p1,edge1,t1,r1,_=F.source_parts(a,src1)
            self.assertIsNot(j0,j1);self.assertNotEqual(t0,t1)
            for t,r in zip(t0+t1,r0+r1):self.assertIs(e.tasks.memo[t],r)
        for t,grant,cost,prior in (r.args for r in probe_rows(e)):
            parent,job,edge,k,definition,args,expanded,end,baseline=F.parts(a,t)
            self.assertIs(e.tasks.memo[t].args[1],F.binding(a,t,grant,e.tasks.memo))
            self.assertEqual(expanded,edge.args[2].args[k:end])
            self.assertNotIn(tuple(expanded),[F.source_parts(a,s)[3] for s in definition.args[1:]])
            self.assertEqual(tuple(grant.args[1].args),tuple(e.tasks.memo[n] for n in expanded))
            self.assertTrue(any(x['status']=='task_dependency' and x['task']==a.pack(t) for x in e.events))
            with self.assertRaises(Invalid):e.tasks.value_proof(t)
        self.assertGreater(e.m.count['fragment_factored_lookup'],0)
        self.assertFalse(e.tasks.active)

    def test_actual_economic_retirement_and_atomic_fallback(self):
        e=finish(fragment_fixture())
        self.assertEqual(len(e.fragments.closed),len(e.fragments.names))
        for row in probe_rows(e):self.assertGreater(row.args[2].atom,row.args[3].atom)
        self.assertTrue(any(x['status']=='shared_task_result' for x in e.events[e.events.index(events(e,'task_fragment_applied')[0])+1:]))
        # Root settles by the unchanged elementary checker despite retirement.
        Q.replay(e.a,e.m,e.root,e.certificate)

    def test_grant_requires_all_exact_checked_records_and_scope(self):
        e=finish(fragment_fixture());a=e.a;m=e.m
        t,grant,*_=probe_rows(e)[0].args
        parent,job,edge,k,definition,args,expanded,end,_=F.parts(a,t)
        memo=dict(e.tasks.memo);del memo[expanded[0]]
        with self.assertRaises(Invalid):F.compute(a,m,t,memo)
        with self.assertRaises(Invalid):F.binding(a,t,grant,memo)
        malformed=a.call('evidence/fragment-grant',t,a.seq(grant.args[1].args[0]))
        with self.assertRaises(Invalid):F.binding(a,t,malformed,e.tasks.memo)
        scoped=C.task(a,args[0].args[0],C.context(a,(args[0].args[0],)))
        with self.assertRaises(Invalid):F.request(a,parent,job,edge,k,definition,(scoped,*args[1:]))
        # Existing completed grant is not a root or foreign-worklet task.
        with self.assertRaises(Invalid):e.tasks.request(None,t)

    def test_name_cannot_be_formed_from_one_episode_or_foreign_binding(self):
        e=finish(fragment_fixture());a=e.a
        definition=next(iter(e.fragments.names.values()));name,l,r=definition.args
        with self.assertRaises(Invalid):F.definition_parts(a,a.call('fragment/definition',name,l,l))
        body,=O.need(name,'fragment/name',1);types,actions=body.args
        bad=a.call('fragment/template',types,a.seq(*actions.args,actions.args[0]))
        with self.assertRaises(Invalid):F.definition_parts(a,a.call('fragment/definition',a.call('fragment/name',bad),l,r))

    def test_forged_source_edge_rejected_on_restore(self):
        e=until(fragment_fixture(),lambda e:bool(e.fragments.names));a=e.a
        partials,sources,names,probes,dropped=O.need(e.fragments.snapshot(),'fragment/book',5)
        definition=names.args[0];name,left,right=definition.args
        job,parent,edge,reads=left.args
        badedge=a.call('agenda/edge',a.symbol('truth'),edge.args[1],edge.args[2])
        forged=a.call('evidence/fragment-source',job,parent,badedge,reads)
        badname=a.call('fragment/definition',name,forged,right)
        altered=a.call('fragment/book',partials,a.seq(*(forged if r is left else r for r in sources.args)),
                       a.seq(badname,*names.args[1:]),probes,dropped)
        with self.assertRaises(Invalid):F.Book.restore(a,e.m,e.fragments.cap,altered,e.tasks,e.agenda)

    def test_inline_composition_cannot_be_restored_as_active(self):
        from psolve.task_runtime import TaskRuntime
        e=finish(fragment_fixture());a=e.a
        t=probe_rows(e)[0].args[0]
        active,memo,unresolved,waiting,links,completed=O.need(e.tasks.snapshot(),'runtime/task-graph',6)
        forged=a.call('runtime/task-graph',a.seq(t),memo,unresolved,waiting,links,completed)
        with self.assertRaises(Invalid):TaskRuntime.restore(a,e.m,e.tasks.cap,e.log,forged)

    def test_exact_resume_partial_source(self):
        e=until(fragment_fixture(),lambda e:bool(e.fragments.partials))
        exact_resume(e,150)

    def test_exact_resume_acquired_name(self):
        e=until(fragment_fixture(),lambda e:bool(e.fragments.names))
        self.assertFalse(e.fragments.probes)
        exact_resume(e,150)

    def test_exact_resume_applied_grant(self):
        e=until(fragment_fixture(),lambda e:bool(e.fragments.probes))
        self.assertTrue(e.fragments.closed)
        exact_resume(e,150)

    def test_exact_bundle_sharing_and_foreign_scope_rejection(self):
        e=finish(fragment_fixture());a=e.a
        rows=bundle_control(e)
        self.assertGreater(rows[1]['bundle_hits'],0)
        self.assertLess(rows[1]['local_checks'],rows[0]['local_checks'])
        self.assertLess(rows[1]['paid'],rows[0]['paid'])
        foreign=C.task(a,e.root,C.context(a,(e.root,)))
        with self.assertRaises(Invalid):C.replay_bundle(a,e.m,((e.root_task,e.certificate),(foreign,e.certificate)))

    def test_live_policy_bundle_reuse(self):
        e=comparison(alternate(3,0))
        row=events(e,'policy_task_checked')[0]
        self.assertGreater(row['shared_replay_nodes'],0)
        self.assertGreater(row['shared_replay_hits'],0)

if __name__=='__main__':unittest.main()
