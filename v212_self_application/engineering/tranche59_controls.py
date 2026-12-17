"""Exposed CP59 controls: purchase, aliases, replay, locality."""
import unittest
from unittest.mock import patch
from tranche58_controls import CLOSURE
from tranche57_controls import first,second,target,program,used,repeat
from tranche54_controls import arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import construction_learning as CL, occurrence_interfaces as OI
from psolve import hypergraph_programs as GP,hypergraph_composition as GC,hypergraph_economics as EC,scoped_proof as C
from psolve.program_kernel import Invalid

WIDEN=dict(CLOSURE,hypergraph_economics=True,hypergraph_economic_feedback=False)
FEEDBACK=dict(WIDEN,hypergraph_economic_feedback=True)

class EconomicControls(unittest.TestCase):
    def test_cheap_owned_purchase_and_exact_resume(self):
        a,m=arena()
        with patch.object(GP,'programs',side_effect=AssertionError('old paired templates')):
            z=bounded(a,m,CL.empty(a),0,100,first,FEEDBACK);cat=train(z);r=used(z);f=r.args[1]
            self.assertEqual(f.args[10].args[0].atom,1);self.assertEqual(OI.economic_mode(f),(True,True))
            self.assertEqual(program(a,r).args[0].op,'gp/scalar');resume(z)
            sources=EC.source_rows(a,m,cat)
            self.assertEqual(len(sources),1);self.assertIs(sources[0].args[0],program(a,r));self.assertEqual(sources[0].args[1].args,cat.args[1].args)
            y=bounded(a,m,cat,0,100,target,FEEDBACK)
            for _ in range(7):y.expand()
            other=resume(y);off=len(y.events)
            while y.status=='searching':y.expand();other.expand()
            self.assertEqual(y.status,'certificate_candidate');self.assertEqual(y.events[off:],other.events)
            self.assertEqual(y.snapshot(),other.snapshot());self.assertEqual(m.count,other.m.count)
            ry=used(y);self.assertEqual(ry.args[1].args[10].args[0].atom,0);self.assertIs(program(a,ry),program(a,r))
            self.assertFalse(any(a.unpack(o['observation']).op=='ec/widen' for o in events(y,'occurrence_step')))
            self.assertTrue(C.replay(a,m,y.root_task,y.certificate))
            self.assertIs(OI.execute(a,m,cat,ry),y.certificate)

    def test_widen_negative_alias_checked_and_deeper_grammar(self):
        a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,FEEDBACK);cat=train(z)
        y=bounded(a,m,cat,0,10,first,FEEDBACK);sp=OI.space(a,m,y.root_task,cat,False,True,True,True,False,True,False,True,True)
        cur=OI.initial(a,sp);aliases=0;stages=[];deep=False
        for _ in range(10):
            k,cur,_=OI.advance(a,m,cur);self.assertNotEqual(k,'checked')
        OI.validate(a,m,y.root_task,cat,cur,False,True,True,True,False,True,False,True,True)
        bad=a.call(cur.op,*cur.args[:-1],a.atom(cur.args[-1].atom+1))
        with self.assertRaises(Invalid):OI.validate(a,m,y.root_task,cat,bad,False,True,True,True,False,True,False,True,True)
        for _ in range(4096):
            k,cur,obs=OI.advance(a,m,cur);self.assertNotEqual(k,'checked')
            if obs.op=='ec/alias':
                recipe,norm,prior=obs.args;self.assertIs(EC.normalize(a,m,recipe.args[1]),norm)
                self.assertIs(norm.args[1],prior.args[1]);self.assertEqual(prior.args[2].atom,'refused');aliases+=1
            elif obs.op=='ec/widen':
                stage=obs.args[1].atom;stages.append(stage)
                if stage==2:
                    deep=any(sum(q.op=='gp/scalar' for q in GC.nodes(r.args[0].args[0]))>=2 for r in obs.args[2].args[1].args[6].args)
            if k=='exhausted':break
        self.assertEqual(k,'exhausted');self.assertEqual(stages,[1,2]);self.assertTrue(deep);self.assertGreater(aliases,0)

    def test_mixed_transfer_and_mode_tamper(self):
        a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,FEEDBACK);cat=train(z)
        y=bounded(a,m,cat,0,100,second,FEEDBACK);cat=train(y)
        v=bounded(a,m,cat,0,100,lambda x:(x+x)*2==(x+x)+84,FEEDBACK);finish(v)
        self.assertEqual(v.status,'certificate_candidate');r=used(v);f=r.args[1]
        self.assertEqual(f.args[10].args[0].atom,0);self.assertTrue(r.args[3].args[3].args)
        self.assertTrue(C.replay(a,m,v.root_task,v.certificate))
        self.assertGreater(sum(a.unpack(e['observation']).op=='ec/alias' for e in events(v,'occurrence_step')),0)
        with self.assertRaises(Invalid):CL.check_occurrence_mode(cat.args[1].args,True,False,True,True,True,False,True,False,True,False)
        stage=a.call('ec/stage',a.atom(2),a.atom(True));badf=a.call(f.op,*f.args[:10],stage)
        with self.assertRaises(Invalid):OI.execute(a,m,cat,a.call(r.op,r.args[0],badf,*r.args[2:]))

if __name__=='__main__':unittest.main()
