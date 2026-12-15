import unittest
from fractions import Fraction
from v151_experiment import *
from psolve import structural_identity as I, reference_evidence as E, lane_task_fusion as F
from v147_experiment import library

class StructuralTests(unittest.TestCase):
    def test_types_children_order(self):
        a=I.Arena(100)
        xs=[True,1,Fraction(1),('x',True),('x',1),('x',Fraction(1)),frozenset((True,'x')),frozenset((1,'x'))]
        refs=[a.intern(x) for x in xs];self.assertEqual(len(set(refs)),len(xs))
        for x,r in zip(xs,refs):
            self.assertIs(a.intern(x),r);self.assertTrue(R.same(a.resolve(r),x))
        self.assertIs(a.intern(frozenset(('x',1))),refs[-1])
        p=a.intern(('shared',('a','b')));q=a.intern(('other',('a','b')))
        self.assertIs(a.resolve(p)[1],a.resolve(q)[1])
        self.assertNotEqual(p,q)
        # Distinct integers with identical Python hashes still distinct.
        import sys
        x,y=1,1+sys.hash_info.modulus
        self.assertEqual(hash(x),hash(y));self.assertIsNot(a.intern(x),a.intern(y))
    def test_foreign_and_bounded(self):
        a,b=I.Arena(1),I.Arena(1);r=a.intern('x');s=b.intern('x')
        for fake in (s,I.Ref(r.slot),I.Ref(-1),I.Ref(True)):
            with self.assertRaises(ValueError):a.resolve(fake)
        with self.assertRaises(I.ArenaFull):a.intern('y')
        self.assertIs(a.intern('x'),r)
        with self.assertRaises(TypeError):a.intern([])
    def test_exact_evidence_portable_and_fallback(self):
        for cap in (0,2,100):
            a=E.ReferenceEvidence(16,True,cap);b=W.WorkEvidence(16)
            for s in (a,b):s.bind('s','f',(),lambda x:(Q.digest(x),type(x).__name__))
            for x in (True,1,Fraction(1),('word',True),('word',1),True,('word',1)):
                self.assertEqual(a.evaluate('s','f',(x,),'r'),b.evaluate('s','f',(x,),'r'))
            self.assertEqual(a.snapshot(),b.snapshot());self.assertEqual(a.cost_rows(),b.cost_rows())
            self.assertEqual(a.report()['snapshot_digest'],b.report()['snapshot_digest'])
        a=E.ReferenceEvidence();a.bind('s','f',(),lambda x:x)
        r=a.arena.intern(('a','b'));first=a.references('s','f',(r,),'r')
        self.assertIs(a.references('s','f',(r,),'q'),first)
        with self.assertRaises(ValueError):a.references('s','f',(I.Arena().intern(('a','b')),),'q')
    def test_wire_reference_bridge_and_collision(self):
        class DerivedFraction(Fraction):pass
        for values in ((Fraction(2),DerivedFraction(2)),(DerivedFraction(2),Fraction(2))):
            s=E.ReferenceEvidence();s.bind('s','f',(),lambda x:x+1)
            a,b=(s.evaluate('s','f',(x,),'r') for x in values)
            self.assertIs(a,b);self.assertEqual(len(s.snapshot()),1)
            self.assertEqual(s.cost_rows(),(('f',1,1,0),))
        from unittest.mock import patch
        s=E.ReferenceEvidence();s.bind('s','f',(),lambda x:x)
        with patch.object(Q,'digest',return_value='collision'):
            s.evaluate('s','f',(True,),'r')
            with self.assertRaises(ValueError):s.evaluate('s','f',(1,),'r')
    def test_recompute_purity(self):
        s=E.ReferenceEvidence(4,False);calls=[]
        s.bind('s','f',(),lambda x:(calls.append(x),len(calls))[1])
        h=s.arena.intern(1);s.references('s','f',(h,),'r')
        with self.assertRaises(ValueError):s.references('s','f',(h,),'r')
    def test_actual_whole_grant_checks(self):
        f=frozen151();policy,name=fixed();g=f['groups'][0]
        class Pause(Exception):pass
        class Capture(H.StructuralPopulation):
            def try_fuse(self,index,l):
                r=self.pop.records.get(l.current_id)
                if r is not None and F.negative(r):
                    self.capture=(index,l,r);raise Pause
                return False
        r=Capture(make_contexts(g,f),tuple(f['arms']),f,library(),'round_robin',policy,name)
        with self.assertRaises(Pause):r.advance(f['screen_trials'])
        index,l,rec=r.capture;head=l.current_id;pos=l.pos;public=l.public();tick=r.pop.tick
        v=l.candidates[l.pos];old=v['expanded'][0];v['expanded'][0]='bad'
        try:
            with self.assertRaises(ValueError):r.dispatch(r.ids[index],('cached_prefix',(head,)))
        finally:v['expanded'][0]=old
        self.assertEqual((l.pos,l.public(),r.pop.tick),(pos,public,tick))
        rec.status='pending'
        try:
            with self.assertRaises(ValueError):r.dispatch(r.ids[index],('cached_prefix',(head,)))
        finally:rec.status='done'
        self.assertEqual((l.pos,l.public(),r.pop.tick),(pos,public,tick))
        with self.assertRaises((ValueError,KeyError)):r.dispatch(r.ids[index],('cached_prefix',(head,'not-a-proof')))
        self.assertEqual((l.pos,l.public(),r.pop.tick),(pos,public,tick))
    def test_ordinary_descriptors_and_dependencies(self):
        from psolve.task_capabilities import Capabilities
        f=frozen151();a=I.Arena(4096)
        expr=T.param('x')*T.param('x')+1
        ds=tuple(Q.descriptor('term',expr,env={'x':x}) for x in (3,5,3,7,5,7,3))
        hs=tuple(a.intern(d) for d in ds)
        self.assertIs(hs[0],hs[2]);self.assertIs(hs[1],hs[4])
        self.assertIs(a.resolve(hs[0])[Q.GOAL],a.resolve(hs[1])[Q.GOAL])
        p=Q.Population(Capabilities(f,{}).handlers(),32,2,32)
        ids=p.submit_many(tuple(a.resolve(h) for h in hs))
        self.assertEqual(ids,tuple(Q.digest(d) for d in ds))
        for x in dict.fromkeys(ids):p.step(x)
        deps=tuple(dict.fromkeys(ids));goal=T.param('a')+T.param('b')+T.param('c')
        d=Q.descriptor('term',goal,deps=deps,options={'input_names':('a','b','c')})
        t=p.submit(a.resolve(a.intern(d)));p.step(t)
        self.assertEqual(p.records[t].public,86)
if __name__=='__main__':unittest.main()
