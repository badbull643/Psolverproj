"""Exposed structural controls, not mathematical discovery benchmarks.

No old problem, supplied solver, reference answer table, or library imported.
This file is OUTSIDE the strict worker source tree.
"""
import collections
import pathlib
import sys
import time
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'strict_source'))
from psolve import base_engine as B, base_objects as O, proof_rules as Q
from psolve import discovery as D, mission as M, residual_unified as U
from psolve.task_runtime import TaskRuntime
from psolve.proof_frontier import ProofFrontier
from psolve.equivalence_graph import EqualityGraph, observed_dominance
from psolve.structural_runtime import RuntimeArena
from psolve.program_kernel import Invalid

def arena():
    m=U.Meter(3_000_000,time.monotonic()+20)
    return RuntimeArena(m),m

def truth(a):
    return Q.const(a,True)

def tp(a):
    return Q.proof(a,truth(a),'truth',(),())

def simple_proof(a,m,g):
    # Fixture construction using the existing explicit one-site foundation.
    # Not installed in strict source, no solver or domain present.
    if g is truth(a):return tp(a)
    for rule,payload in Q.propose(a,m,g,()):
        if rule=='elementary-replace':
            try:needs=Q.checked_premises(a,m,g,rule,payload)
            except Invalid:continue
            return Q.proof(a,g,rule,payload,tuple(simple_proof(a,m,x) for x in needs))
    raise AssertionError('fixture is not a true elementary equality')

CONFIG=dict(paid_cap=3_000_000,wall_seconds=20,syntax_cost=1,syntax_terms=200,
            proof_steps=16,frontier_states=200,checkpoint_every=10,
            memory_bytes=256*1024*1024,library_cap=16)

def discovery():
    a,m=arena()
    task=B.mission_task(a,dict(schema=M.SCHEMA,kind='evaluate',parameters={},term='True and (False or True)'))
    e=D.Discovery(a,m,task,CONFIG);e.initialize()
    return e

def finish(e):
    for i in range(200):
        if e.status!='searching':break
        e.expand()
    return e

class Controls(unittest.TestCase):
    def test_checked_task_and_shared_result(self):
        a,m=arena();events=[];r=TaskRuntime(a,m,100,events.append)
        p=r.proof_task(truth(a));task=B.req(a,'subtask',p)
        self.assertEqual(r.request(None,task),('open',p))
        self.assertEqual(r.request(p,p),('cycle',None))
        r.complete_proof(p,tp(a))
        self.assertIn(task,r.memo)
        self.assertEqual(r.request(None,p),('solved',r.memo[p]))
        self.assertEqual(r.active,[])
        self.assertIn('task_dependency',[x['status'] for x in events])

    def test_checked_name_and_failed_contract(self):
        a,m=arena();r=TaskRuntime(a,m,100,lambda _:None)
        p=r.proof_task(truth(a));claim=a.call('claim',p,a.atom(True))
        name=B.req(a,'name',claim)
        self.assertEqual(r.request(None,name),('open',p))
        r.complete_proof(p,tp(a))
        self.assertIs(r.result(name).args[1],a.call('definition/checked',claim))
        wrong=B.req(a,'name',a.call('claim',p,a.atom(False)))
        self.assertEqual(r.request(None,wrong),('unresolved',None))
        self.assertNotIn(wrong,r.memo)

    def test_foreign_proof_and_task_denied(self):
        a,m=arena();r=TaskRuntime(a,m,100,lambda _:None)
        b,_=arena();foreign=B.req(b,'subtask',B.req(b,'prove',truth(b),b.call('logic/empty')))
        with self.assertRaises(Invalid):r.request(None,foreign)
        p=r.proof_task(truth(a));r.request(None,p)
        bad=Q.proof(a,truth(a),'truth',(a.atom(42),),())
        with self.assertRaises(Invalid):r.complete_proof(p,bad)
        self.assertNotIn(p,r.memo)
        with self.assertRaises(Invalid):r.request(p,B.req(a,'prove',truth(a),a.call('logic/nonempty')))

    def test_unsupported_wrapper_unwinds(self):
        a,m=arena();r=TaskRuntime(a,m,100,lambda _:None)
        t=B.req(a,'subtask',B.req(a,'unsupported'))
        self.assertEqual(r.request(None,t),('unresolved',None))
        self.assertEqual(r.active,[])
        self.assertEqual(r.waiting,{})
        self.assertNotIn(t,r.memo)

    def test_bounded_unresolved_not_false(self):
        a,m=arena();r=TaskRuntime(a,m,100,lambda _:None)
        p=r.proof_task(Q.const(a,False));t=B.req(a,'subtask',p)
        r.request(None,t);r.abandon_proof(p,'fixture bounded outcome')
        self.assertIn(p,r.unresolved);self.assertIn(t,r.unresolved)
        self.assertEqual(r.memo,{})
        self.assertEqual(r.request(None,p),('unresolved',None))

    def test_live_root_and_learned_empty(self):
        e=discovery()
        self.assertEqual(len(e.library.args),0)
        self.assertEqual(len(e.growth.defs),0)
        finish(e)
        self.assertEqual(e.status,'certificate_candidate')
        self.assertIn(e.task,e.tasks.memo)
        self.assertEqual(e.tasks.active,[])
        self.assertGreater(len(e.frontier.edges),0)
        es=[x['status'] for x in e.events]
        self.assertIn('task_dependency',es)
        self.assertIn('shared_task_result',es)
        Q.replay(e.a,e.m,e.root,e.certificate)

    def test_checkpoint_resume(self):
        e=discovery()
        for i in range(5):e.expand()
        self.assertEqual(e.status,'searching')
        a=e.a;m=e.m;a.m=None
        wire=e.snapshot();taskwire=a.pack(e.task);paid=m.paid;counts=dict(m.count)
        a.m=m
        finish(e)
        a.m=None
        expected=e.snapshot();a.m=m
        b,n=arena();b.m=None;t=b.unpack(taskwire)
        other=D.Discovery.restore(b,n,t,CONFIG,wire)
        n.paid=paid;n.count=collections.Counter(counts);b.m=n
        finish(other)
        self.assertEqual(other.status,'certificate_candidate')
        self.assertEqual(n.paid,m.paid)
        self.assertEqual(n.count,m.count)
        b.m=None
        self.assertEqual(other.snapshot(),expected)
        b.m=n

    def test_collective_avoidance(self):
        a,m=arena();f=ProofFrontier(a,m,100)
        atom=truth(a);false=Q.const(a,False)
        l=a.call('term/and',atom,atom);r=a.call('term/or',atom,false)
        g=a.call('term/or',l,r)
        for head,rule in ((atom,'truth'),(l,'and-intro'),(r,'or-left'),(g,'or-left'),(g,'or-right')):
            f.append(head,rule,(),Q.checked_premises(a,m,head,rule,()))
        for ban in (a.seq(l),a.seq(r)):
            x=f.avoid(g,ban)
            self.assertEqual(x.args[3].atom,'observed-witness')
            Q.replay(a,m,g,x.args[4])
        x=f.avoid(g,a.seq(l,r))
        self.assertEqual(x.args[3].atom,'observed-graph-no-route')
        self.assertNotIn(g,x.args[4].args)
        with self.assertRaises(Invalid):f.avoid(g,a.seq(g))

    def test_avoidance_rechecks_edges(self):
        a,m=arena();f=ProofFrontier(a,m,100)
        f.append(Q.const(a,False),'truth',(),())
        with self.assertRaises(Invalid):f.avoid(Q.const(a,False),a.seq())

    def test_equality_aliases_and_proof_path(self):
        a,m=arena();g=EqualityGraph(a,m,100)
        one=Q.const(a,1);two=Q.const(a,2)
        l=a.call('term/add',one,one);r=a.call('term/mul',two,one)
        for x,y in ((l,two),(two,r)):
            q=a.call('term/eq',x,y)
            self.assertTrue(g.observe(simple_proof(a,m,q)))
        self.assertEqual(len(g.nodes),3)
        self.assertEqual(len(g.explain(l,r).args[3].args),2)
        self.assertEqual(len(g.edges),2)
        # Same-demand synthetic profiles are engineering wiring controls,
        # not measurements or engine policy activation.
        d=a.call('test/demand')
        good=a.call('evidence/alias-profile',l,d,a.atom(3),a.atom(2),a.seq(),a.seq(d))
        costly=a.call('evidence/alias-profile',r,d,a.atom(4),a.atom(8),a.seq(d),a.seq(d))
        proposal=observed_dominance(a,m,g,good,costly)
        self.assertEqual(proposal.op,'evidence/defer-alias-proposal')
        self.assertEqual(len(g.nodes),3)
        other=a.call('evidence/alias-profile',r,a.call('test/other-demand'),a.atom(4),a.atom(8),a.seq(d),a.seq(d))
        self.assertIsNone(observed_dominance(a,m,g,good,other))

    def test_fake_equality_denied(self):
        a,m=arena();g=EqualityGraph(a,m,100)
        p=Q.proof(a,a.call('term/eq',Q.const(a,1),Q.const(a,2)),'truth',(),())
        with self.assertRaises(Invalid):g.observe(p)
        self.assertEqual(g.edges,[])

if __name__=='__main__':unittest.main(verbosity=2)
