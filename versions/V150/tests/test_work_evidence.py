import unittest
from v150_experiment import *
from v147_experiment import make_contexts,library
from psolve import lane_task_fusion as F
class EvidenceTests(unittest.TestCase):
    def test_exact_scope(self):
        calls=[];s=W.WorkEvidence(4)
        s.bind('a','f',('scope_a',),lambda x:(calls.append(x),x+1)[1])
        a=s.evaluate('a','f',(7,),'first');b=s.evaluate('a','f',(7,),'second')
        self.assertIs(a,b);self.assertEqual(calls,[7]);self.assertEqual(a.value,8)
        self.assertEqual(s.evaluate('a','f',(8,),'first').value,9)
        with self.assertRaises(ValueError):s.bind('a','f',('scope_b',),lambda x:x)
        s.bind('b','f',('scope_b',),lambda x:x-1)
        self.assertEqual(s.evaluate('b','f',(7,),'first').value,6)
    def test_recompute_ablation_and_cap(self):
        s=W.WorkEvidence(1,reuse=False);s.bind('a','f',(),lambda x:x*x)
        x=s.evaluate('a','f',(2,),'p');y=s.evaluate('a','f',(2,),'q')
        self.assertEqual(x,y);self.assertEqual(s.counts['f']['computations'],2)
        s.evaluate('a','f',(3,),'p');self.assertEqual(s.counts['f']['unretained'],1);self.assertEqual(len(s.snapshot()),1)
        self.assertEqual(T.fast(W.work_query())({'_work':s.cost_rows()}),(3,0,1))
    def test_immutable_and_purity(self):
        s=W.WorkEvidence(3,reuse=False);a=[0]
        def f(x):a[0]+=1;return a[0]
        s.bind('a','bad',(),f);x=s.evaluate('a','bad',(1,),'p')
        with self.assertRaises(Exception):x.value=9
        with self.assertRaises(ValueError):s.evaluate('a','bad',(1,),'q')
    def test_guard_rechecks_live_status_and_whole_grant(self):
        f=frozen();policy,name=fixed();g=f['groups'][0]
        class Pause(Exception):pass
        class Capture(S.SharedLanePopulation):
            def try_fuse(self,index,l):
                r=self.pop.records.get(l.current_id)
                if r is not None and F.negative(r):
                    self.capture=(index,l,r);raise Pause
                return False
        r=Capture(make_contexts(g,f),tuple(f['arms']),f,library(),'round_robin',policy,name)
        with self.assertRaises(Pause):r.advance(f['screen_trials'])
        index,l,rec=r.capture;head=l.current_id;pos=l.pos;public=l.public();tick=r.pop.tick
        # Pure evidence is already prepared; changing authoritative state
        # must still reject. Restore after deliberate hostile host test.
        rec.status='pending'
        try:
            with self.assertRaises(ValueError):r.dispatch(r.ids[index],('cached_prefix',(head,)))
        finally:rec.status='done'
        self.assertEqual((l.pos,l.public(),r.pop.tick),(pos,public,tick))
        with self.assertRaises((ValueError,KeyError)):r.dispatch(r.ids[index],('cached_prefix',(head,'not-a-proof')))
        self.assertEqual((l.pos,l.public(),r.pop.tick),(pos,public,tick))
    def test_portable_typed_identity(self):
        s=W.WorkEvidence(8);s.bind('scope','which',(),lambda x:type(x).__name__)
        a=s.evaluate('scope','which',(True,),'x');b=s.evaluate('scope','which',(1,),'x')
        self.assertEqual((a.value,b.value),('bool','int'));self.assertNotEqual(a.identity,b.identity)
        self.assertEqual(s.evaluate('scope','which',(True,),'other').identity,a.identity)
        with self.assertRaises(ValueError):s.bind('scope','which',(True,),lambda x:x)
        # Nested exact identity must also distinguish boolean and integer.
        s.bind('scope','nested',(),lambda x:type(x[0]).__name__)
        self.assertEqual(s.evaluate('scope','nested',((True,),),'x').value,'bool')
        self.assertEqual(s.evaluate('scope','nested',((1,),),'x').value,'int')
    def test_scope_cap_zero(self):
        s=W.WorkEvidence(0);s.bind('a','f',(),lambda x:x)
        for _ in range(2):self.assertEqual(s.evaluate('a','f',(1,),'x').value,1)
        self.assertEqual(s.counts['f'],dict(hits=0,computations=2,unretained=2))
if __name__=='__main__':unittest.main()
