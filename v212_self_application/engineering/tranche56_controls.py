"""Exposed hypergraph controls: no provided witnesses or winning programs."""
import unittest
from unittest.mock import patch
from tranche54_controls import WIDE,arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import occurrence_interfaces as OI,hypergraph_interfaces as HI,hypergraph_runtime as HR
from psolve import construction_learning as CL,scoped_proof as C,terms as T
from psolve.program_kernel import Invalid

SERIAL=dict(WIDE,occurrence_interfaces=True,occurrence_counts=False,hypergraph_interfaces=True,hypergraph_batch=False)
BATCH=dict(SERIAL,hypergraph_batch=True)

def used(z):return z.a.unpack(events(z,'occurrence_used')[0]['receipt'])

def source(a,m,config=BATCH):
    z=bounded(a,m,CL.empty(a),0,100,lambda x:x+x==74,config);cat=train(z)
    return z,cat

class HypergraphControls(unittest.TestCase):
    def test_competed_fold_and_independent_source_reuse(self):
        a,m=arena()
        # The old adapter and its direct count instruction must not run.
        with patch.object(OI,'frontier',side_effect=AssertionError('old adapter')),patch.object(OI,'resolve_count',side_effect=AssertionError('old count')):
            z,cat=source(a,m)
            r=used(z);f=r.args[1];code=r.args[3].args[0]
            folds=[p for p in OI.leaves(a,code) if p.op=='choice/hyper-fold']
            self.assertEqual(len(folds),1)
            self.assertEqual(folds[0].args[2].atom,'term/add')
            self.assertGreaterEqual(len({x.args[0].args[2].atom for x in f.args[6].args}),4)
            starts=[a.unpack(v['observation']).args[1] for v in events(z,'occurrence_step') if a.unpack(v['observation']).op=='hyper/start']
            self.assertGreater(len({p.args[2].atom for recipe in starts for p in OI.leaves(a,recipe.args[0]) if p.op=='choice/hyper-fold'}),1)
            self.assertTrue(C.replay(a,m,z.root_task,z.certificate))
            CL.verify_catalogue(a,m,cat,64);resume(z)
            y=bounded(a,m,cat,0,100,lambda x:(x+5)+(x+9)==108,BATCH)
            finish(y);self.assertEqual(y.status,'certificate_candidate')
            ri=used(y);self.assertIs(ri.args[3].args[2],a.atom(None)) # new whole recipe
            self.assertIs(ri.args[3].args[3].args[0].args[1],cat.args[1].args[0]) # reused fold independently
            cat=train(y)
            v=bounded(a,m,cat,0,100,lambda x:165==(x+x)+x,BATCH)
            for _ in range(7):v.expand()
            other=resume(v);off=len(v.events)
            while v.status=='searching':v.expand();other.expand()
            self.assertEqual(v.status,'certificate_candidate')
            self.assertEqual(v.events[off:],other.events);self.assertEqual(v.snapshot(),other.snapshot())
            self.assertEqual(m.count,other.m.count)
            rv=used(v);self.assertIs(rv.args[3].args[2],cat.args[1].args[0])
            self.assertEqual(len(rv.args[1].args[1].args[0].args[2].args),3)
            self.assertTrue(C.replay(a,m,v.root_task,v.certificate))
            train(v);resume(v)

    def test_multiway_hyperedges_and_checked_fanout(self):
        a,m=arena();_,cat=source(a,m)
        cat=train(bounded(a,m,cat,0,100,lambda x:(x+5)+(x+9)==108,BATCH))
        y=bounded(a,m,cat,0,100,lambda x:((x+4)+(x+11))+x==159,BATCH)
        finish(y);self.assertEqual(y.status,'certificate_candidate')
        r=used(y);self.assertTrue(C.replay(a,m,y.root_task,y.certificate));self.assertIs(OI.execute(a,m,cat,r),y.certificate)
        hg=r.args[1].args[4];self.assertTrue(any(e.args[0].atom=='identity' and len(e.args[2].args)==3 for e in hg.args[2].args))
        self.assertTrue(any(e.args[0].atom=='constructor' and len(e.args[2].args)==2 for e in hg.args[2].args))
        obs=[a.unpack(v['observation']) for v in events(y,'occurrence_step')]
        admitted=[o for o in obs if o.op=='hyper/admitted']
        self.assertTrue(any(len(o.args[2].args)>1 for o in admitted))
        self.assertTrue(any(o.args[4].atom for o in admitted))
        # Every placement is individually kernel-checkable.
        for o in admitted:
            for e in o.args[2].args:
                t,rule,pl,needs=e.args
                self.assertEqual(C.checked_premises(a,m,t,rule.atom,pl.args),needs.args)
        # Hypergraph vertices distinguish two shared expression occurrences.
        q=bounded(a,m,cat,0,100,lambda x:(x+7)+(x+7)==112,BATCH)
        f=HI.frontier(a,m,q.root_task,True)
        self.assertEqual([len(x.args[2].args) for x in f.args[1].args],[2,2])
        self.assertTrue(any(e.args[0].atom=='identity' and len(e.args[2].args)==2 for e in f.args[4].args[2].args))

    def test_mode_scope_negative_and_tamper(self):
        a,m=arena();z,cat=source(a,m)
        r=used(z);f=r.args[1]
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False,True,False)
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,True)
        old=f.args[4];badgraph=a.call(old.op,*old.args[:2],a.seq(*old.args[2].args[1:]))
        badf=a.call(f.op,*f.args[:4],badgraph,*f.args[5:])
        with self.assertRaises(Invalid):OI.execute(a,m,CL.empty(a),a.call(r.op,r.args[0],badf,*r.args[2:]))
        y=bounded(a,m,cat,0,10,lambda x:x+x+x==165,BATCH)
        sp=OI.space(a,m,y.root_task,cat,False,True,True);s=OI.initial(a,sp)
        for _ in range(10):
            k,s,o=OI.advance(a,m,s);self.assertNotEqual(k,'checked')
        OI.validate(a,m,y.root_task,cat,s,False,True,True)
        bad=a.call(s.op,*s.args[:3],a.atom(s.args[3].atom+1))
        with self.assertRaises(Invalid):OI.validate(a,m,y.root_task,cat,bad,False,True,True)
        for _ in range(4096):
            k,o,_=OI.advance(a,m,s);self.assertNotEqual(k,'checked')
            if k=='exhausted':break
            s=o
        self.assertEqual(k,'exhausted')
        scoped=C.task(a,y.root_task.args[0],C.context(a,(a.call('term/const',a.atom(True)),)))
        self.assertIsNone(OI.space(a,m,scoped,cat,False,True,True))
        x=T.var('x');q=C.task(a,a.term(T.exists(x,T.integers(None,None),T.exists(T.var('y'),T.integers(None,None),x+x==74))))
        self.assertIsNone(OI.space(a,m,q,cat,False,True,True))

if __name__=='__main__':unittest.main()
