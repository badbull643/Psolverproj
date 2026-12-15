"""Development checks, not a blind evaluation."""
import unittest,copy,random
from psolve import preference_learning as L,reasoning as R,task_population as Q,evidence_allocation as E,recursive_bounds as D,costed_bounds as C,bound_composition as B
from v163_experiment import Runtime,controller

class PreferenceTests(unittest.TestCase):
    def test_synthesizes_other_choice_rule(self):
        rt=Runtime();obs=[(((0,4,3,11),(1,5,2,10),(2,3,1,12)),1),(((0,8,1,14),(1,3,5,9),(2,2,5,12)),1),(((0,7,1,6),(1,9,5,6)),1)]
        r=L.learn(rt,obs,4,(2,));self.assertEqual(r['status'],'reconstructed');self.assertGreater(r['pairs'],0)
        for rows,w in obs:
            task,i=L.choose(rt,r['name'],rows);self.assertEqual(i,w);self.assertEqual(rt.pop.records[task].status,'done')
        self.assertTrue(all(rt.pop.records[x['task']].status=='done' for x in r['steps']))
        self.assertEqual(r['name'],L.make_name(*L.read_name(r['name'])))
    def test_contradictory_preference_fails(self):
        rows=((0,2,3,4),(1,3,4,5));r=L.learn(Runtime(),[(rows,0),(rows,1)],4,(2,))
        self.assertEqual(r['status'],'unresolved');self.assertIsNone(r['name']);self.assertEqual(r['unresolved'],2)
    def test_empty_no_invention(self):
        self.assertEqual(L.learn(Runtime(),[(((0,1,1,1),),0)],4,(2,))['status'],'no_information')
    def test_name_and_offer_validation(self):
        name=L.make_name(4,(2,),(('neg',('div',('field',1),('field',2))),))
        bad=copy.deepcopy(name);bad['name']='foreign'
        with self.assertRaises(ValueError):L.read_name(bad)
        for rows in [(),((0,1,0,1),),((0,1,1,1),(0,2,1,1))]:
            with self.assertRaises(ValueError):L.choose(Runtime(),name,rows)
        with self.assertRaises(ValueError):L.make_name(4,(2,),(('div',('field',1),('field',0)),))
    def test_policy_choices_do_not_grant_proof_authority(self):
        # A deliberately poor policy still cannot certify a false optimum.
        name=L.make_name(4,(2,),(('field',1),));rng=random.Random(163);n=8
        es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<.4))
        c=controller(Runtime(),name);cert=D.drain(c.optimize(tuple(range(n)),es,5));v=E.verify(n,es,cert)
        opt=max(m.bit_count() for m in range(1<<n) if not any(e&m==e for e in es))
        self.assertLessEqual(v['lower'],opt);self.assertGreaterEqual(v['upper'],opt)
        self.assertEqual(c.reserve,0);self.assertLessEqual(c.paid(),C.Cost(192000).work_cap)
    def test_non_equivalent_teachers_can_be_represented(self):
        rows=((0,1,10,7),(1,2,10,4));p1=L.make_name(4,(2,),(('field',1),));p2=L.make_name(4,(2,),(('neg',('field',1)),))
        self.assertEqual(L.choose(Runtime(),p1,rows)[1],0);self.assertEqual(L.choose(Runtime(),p2,rows)[1],1)

if __name__=='__main__':unittest.main()
