"""Exposed engineering controls. All source origins come from live consumers."""
import unittest
from unittest.mock import patch
from tranche2_controls import arena
from tranche42_controls import events
from tranche49_controls import episode,train
from tranche50_controls import resume
from tranche52_controls import CONFIG as OLD,deeper
from psolve import graph_interfaces as GI,construction_learning as CL,scoped_proof as C,terms as T,discovery as D
from psolve import durable_fragments as DF,proof_transfer as PT
from psolve.program_kernel import Invalid

CONFIG=dict(OLD,graph_interfaces=True)

def bounded(a,m,cat,lo,hi,body,config=CONFIG):
    x=T.var('x')
    t=C.task(a,a.term(T.exists(x,T.integers(lo,hi),body(x))))
    z=D.Discovery(a,m,t,config)
    if cat is not CL.empty(a):z.choices.inherit(cat)
    z.initialize();return z

def finish(z,n=6000):
    for _ in range(n):
        if z.status!='searching':break
        z.expand()
    return z

def source():
    a,m=arena();z=deeper(a,m,CONFIG)
    cat=train(z)
    assert events(z,'graph_interface_acquired') and not z.choices.bundles
    return a,m,z,cat

class GraphControls(unittest.TestCase):
    def test_grouped_cross_shape_and_active_resume(self):
        a,m,z,cat=source()
        graph=GI.compile_origin(a,m,z.choices.entries[0])
        self.assertEqual(len(graph.args[2].args),7)
        self.assertEqual(len(graph.args[4].args),13)
        with patch.object(DF,'flow',side_effect=AssertionError('old adapter')),patch.object(PT,'peel',side_effect=AssertionError('old matcher')):
            y=episode(a,m,cat,lambda x:10450==((x+7)*11)*19,CONFIG)
            self.assertTrue(events(y,'cold_acquisition_offered'))
            self.assertTrue(events(y,'graph_transfer_offered'))
            for _ in range(12):y.expand()
            j=next(j for j in y.agenda.jobs.values() if j.lane=='graph-transfer')
            self.assertGreater(j.state.args[5].atom,2)
            other=resume(y);offset=len(y.events)
            for _ in range(6000):
                if y.status!='searching':break
                y.expand();other.expand()
            self.assertEqual(y.status,'certificate_candidate')
            self.assertEqual(y.events[offset:],other.events)
            self.assertEqual(m.count,other.m.count)
            self.assertEqual(y.snapshot(),other.snapshot())
            used=events(y,'graph_transfer_used')[0]
            receipt=a.unpack(used['receipt'])
            self.assertIs(GI.execute(a,m,y.root_task,cat,receipt.args[0]),receipt)
            self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
            y.acquire_root_choices()
            self.assertTrue(any(e.op=='definition/choice-origin-graph' for e in y.choices.entries))
            CL.verify_catalogue(a,m,y.choices.catalogue(),64)
            resume(y)
            inherited=y.choices.catalogue()
            v=episode(a,m,inherited,lambda x:((13*(x+5))*17)==15470,CONFIG)
            self.assertTrue(any(p.args[1].args[0].op=='definition/choice-origin-graph'
                                for p in GI.plans(a,m,v.root_task,inherited).args))

    def test_branching_bounds_checked_and_false_refused(self):
        a,m=arena()
        z=bounded(a,m,CL.empty(a),0,100,lambda x:3*(11*x-8)==273)
        cat=train(z);self.assertFalse(z.choices.bundles)
        graph=GI.compile_origin(a,m,z.choices.entries[0])
        self.assertTrue(any(n.args[1].atom=='integer-member' and len(n.args[3].args)==2 for n in graph.args[4].args))
        y=bounded(a,m,cat,5,90,lambda x:596==(13*x-7)*4)
        finish(y);self.assertTrue(events(y,'graph_transfer_used'))
        self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
        bad=bounded(a,m,cat,40,60,lambda x:596==(13*x-7)*4)
        ps=GI.plans(a,m,bad.root_task,cat);self.assertTrue(ps.args)
        s=GI.initial(a,ps);statuses=[]
        for _ in range(500):
            status,s,obs=GI.advance(a,m,s);statuses.append(status)
            if status in ('checked','exhausted'):break
        self.assertIn('refused',statuses);self.assertEqual(status,'exhausted')
        self.assertNotIn('checked',statuses)

    def test_tamper_scope_and_repeated_occurrence(self):
        a,m,z,cat=source()
        y=episode(a,m,cat,lambda x:10450==((x+7)*11)*19,CONFIG)
        ps=GI.plans(a,m,y.root_task,cat);s=GI.initial(a,ps)
        for _ in range(8):_,s,_=GI.advance(a,m,s)
        bad=a.call(s.op,*s.args[:5],a.atom(s.args[5].atom+1))
        with self.assertRaises(Invalid):GI.validate(a,m,y.root_task,cat,bad)
        p=ps.args[0];wrong=a.call(p.op,*p.args[:4],a.call('term/const',a.atom(123)),p.args[5])
        with self.assertRaises(Invalid):GI.execute(a,m,y.root_task,cat,wrong)
        scoped=C.task(a,y.root_task.args[0],C.context(a,(a.call('term/const',a.atom(True)),)))
        self.assertFalse(GI.plans(a,m,scoped,cat).args)
        r=episode(a,m,cat,lambda x:(x+2)*(x+2)==49,CONFIG)
        self.assertFalse(GI.plans(a,m,r.root_task,cat).args)
        e=z.choices.entries[0];bad=a.call(e.op,*e.args[:3],a.atom(None))
        with self.assertRaises(Invalid):GI.compile_origin(a,m,bad)

if __name__=='__main__':unittest.main()
