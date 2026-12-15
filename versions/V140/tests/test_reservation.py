import unittest
from psolve import reservation as V,opportunity as U,decision as E,strategy as Q
from opportunity_experiment import load,settings,task
class ReservationTests(unittest.TestCase):
    def test_context_learns_to_wait(self):
        f,g,p,_=load();_,lim,q=settings(f)
        tr=tuple(task('delayed_guard',x) for x in ('ZTrainA','ZTrainB'))
        diag=[U.run(E.probe_descriptor(t,g,p['prior'],lim),q) for t in tr]
        routes=U.admit(U.fit(tr,diag,False));table=V.fit(tr,diag,routes);plans=V.admit(table)
        self.assertEqual(len(plans),1);self.assertGreater(plans[0]['ordinal'],0)
        t=task('delayed_guard','ZFresh')
        r=V.policy(g,p['prior'],q,'reserved_fixed',routes,p['routes'],plans)
        w=V.run(t,g,r,lim);self.assertTrue(V.verify(t,g,r,lim,w,True))
        self.assertGreater(U.view(w['run'])['later'],0)
        greedy=V.run(t,g,V.policy(g,p['prior'],q,'learned_fixed',routes,p['routes'],plans),lim)
        self.assertLess(U.view(w['run'])['charged_probes'],U.view(greedy['run'])['charged_probes'])
        unknown=task('named_chain','ZFresh')
        self.assertIsNone(V.run(unknown,g,r,lim)['reservation'])
        with self.assertRaises(ValueError):V.validate_plans([dict(plans[0],ordinal=99)])
if __name__=='__main__':unittest.main()
