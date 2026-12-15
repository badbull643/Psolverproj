import random,unittest,copy,time
from psolve import resumable_optimization as O,projection as P,compose_agenda as A,reasoning as R
from v145_experiment import frozen,ROOT,read

class ResumeTests(unittest.TestCase):
    def test_random_prefix_and_exhaustive_truth(self):
        rng=random.Random(145)
        for n in range(1,9):
            for _ in range(8):
                edges=tuple(sorted(set(rng.randrange(1,1<<n) for _ in range(12)),key=lambda e:(e.bit_count(),e)))
                truth=max(m.bit_count() for m in range(1<<n) if not any(m&e==e for e in edges))
                s=O.MaximumSession(n,edges,restarts=1,seed=8);heap=s.heap;seen=s.seen
                for cap in (1,2,5,30,1000):
                    q=s.advance(cap)
                    self.assertEqual(q,P.maximum_search(n,edges,cap,1,8))
                    self.assertLessEqual(q['relaxation_lower'],truth);self.assertGreaterEqual(q['upper'],truth)
                    self.assertIs(s.heap,heap);self.assertIs(s.seen,seen)
                self.assertEqual(q['upper'],truth);self.assertTrue(q['proved_relaxation']);self.assertEqual(s.greedy_calls,1)
    def test_wall_resume_retains_exact_frontier(self):
        n=10;edges=tuple(1<<i|1<<j for i in range(n) for j in range(i+1,n) if (i+j)%3)
        s=O.MaximumSession(n,edges,1)
        q=s.advance(100,deadline_ns=0);self.assertEqual(s.stop,'wall_cutoff');self.assertEqual(q['expanded'],0)
        self.assertEqual(s.advance(5),P.maximum_search(n,edges,5,1));before=s.snapshot()
        self.assertEqual(s.advance(100,deadline_ns=0),before)
        self.assertEqual(s.advance(100),P.maximum_search(n,edges,100,1));self.assertEqual(s.greedy_calls,1)
    def test_reject_invalid_limits_and_masks(self):
        for args in [(-1,()),(2,(0,)),(2,(4,)),(2,(-1,))]:
            with self.assertRaises(ValueError):O.MaximumSession(*args)
        s=O.MaximumSession(7,(3,6,12,24,48,96,65),1)
        for cap in (0,100001,True):
            with self.assertRaises(ValueError):s.advance(cap)
        s.advance(100)
        if s.nodes>1:
            with self.assertRaises(ValueError):s.advance(1)
    def test_empty_family(self):
        s=O.MaximumSession(8,())
        self.assertEqual(s.advance(300),P.maximum_search(8,(),300))
        self.assertEqual(s.snapshot()['upper'],8)
    def test_verified_transport_and_tamper(self):
        rows=read(ROOT/'pair_gap_primitive_pause.json')['results'][:1]+read(ROOT/'cycle_cover_primitive_pause.json')['results'][:1]
        for r in rows:
            cert=r['certificate'];s=O.VerifiedMaximumSession(cert)
            for cap in (1,10,100):
                self.assertEqual(s.advance(cap),A.optimize(s.ctx,cert,node_cap=cap))
            self.assertEqual(s.witness_checks,3)
            bad=copy.deepcopy(cert);bad['signature'][2]=not bad['signature'][2]
            with self.assertRaises(ValueError):O.VerifiedMaximumSession(bad)
        cert=read(ROOT/'existential_avoid_primitive_pause.json')['results'][0]['certificate']
        with self.assertRaises(P.Unsupported):O.VerifiedMaximumSession(cert)

if __name__=='__main__':unittest.main()
