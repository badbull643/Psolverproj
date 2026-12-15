"""Regression of the mathematical encoding and exact documented boundary."""
import json, unittest
from psolve import terms as T, reasoning as R, projection as P, compose_agenda as A
from psolve import budget_naming as B, resumable_optimization as O
from v156_stress import source, independent_lines, literal_witness, ROOT, F

class CapSetStress(unittest.TestCase):
    def test_small_full_semantics(self):
        g,_,edges=independent_lines(2)
        best=0
        for m in range(1<<len(g)):
            w=frozenset(x for i,x in enumerate(g) if m>>i&1)
            valid=not any(e&m==e for e in edges)
            self.assertEqual(literal_witness(2,w),valid)
            if valid:best=max(best,len(w))
        self.assertEqual(best,4)
    def test_admission_boundary(self):
        for d in (3,4):
            c=A.context(source(),{'N':d},F['assignment_cap'])
            self.assertEqual(c.mode,'universal')
            with self.assertRaisesRegex(A.Unsupported,'literal training cap'):
                B.Agenda([c],B.Registry(),12,2500,40000)
        with self.assertRaisesRegex(P.Unsupported,'ground size cap'):
            P.inspect(P.descriptor(source(),{'N':5}))
    def test_existing_exact_projection_and_optimizer(self):
        cert=P.projection(P.descriptor(source(),{'N':2}),F['assignment_cap'])
        self.assertTrue(P.check_projection(cert,True));self.assertTrue(cert['complete'])
        g=R.decode(cert['ground']);edges=[r['mask'] for r in cert['conflicts']]
        self.assertEqual({frozenset(v for i,v in enumerate(g) if e>>i&1) for e in edges},independent_lines(2)[1])
        s=O.MaximumSession(len(g),edges)
        for cap in (1,10,3000):
            r=s.advance(cap);self.assertLessEqual(r['relaxation_lower'],4);self.assertGreaterEqual(r['upper'],4)
        self.assertTrue(r['proved_relaxation'])
    def test_discovered_transfer_replay(self):
        c=json.loads((ROOT/'construction.json').read_text())
        cert=json.loads((ROOT/'transfer_certificate_3.json').read_text())
        name=cert['program']['name']
        self.assertIn(name,c['checked'])
        proof=c['checked'][name]['checks'][0]['certificate']
        self.assertEqual(proof['parameters'],{'N':2})
        self.assertTrue(A.verify(proof));self.assertTrue(A.verify(cert))
        self.assertEqual(R.decode(cert['candidate_rows']),frozenset(independent_lines(3)[1]))
    def test_heldout_larger_result_witness_and_intervals(self):
        for d in (2,3,4):
            run=json.loads((ROOT/('projection_'+str(d)+'.json')).read_text())
            self.assertTrue(run['projection_replayed'])
            prior=(0,3**d)
            for stage in run['stages']:
                lo,hi=stage['lower'],stage['upper']
                self.assertTrue(prior[0]<=lo<=hi<=prior[1])
                self.assertEqual(len(R.decode(stage['witness'])),lo)
                self.assertTrue(literal_witness(d,R.decode(stage['witness'])))
                prior=lo,hi
