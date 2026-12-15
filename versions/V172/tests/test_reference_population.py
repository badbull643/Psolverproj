import unittest,random
from fractions import Fraction
from unittest.mock import patch
from psolve import compositional_objects as C,reference_population as P,structural_identity as I,task_population as Q,task_capabilities as K,terms as T,reasoning as R,compose_agenda as A

class ObjectTests(unittest.TestCase):
    def test_composition_and_portable_bytes(self):
        a=C.Objects(1000,0,4096)
        x=a.intern(('quoted"','🌍',Fraction(2,3)));y=a.intern(frozenset((('a',1),('a',True),'å')))
        h=a.compose(tuple,(x,y));value=(a.resolve(x),a.resolve(y))
        self.assertIs(h,a.intern(value));self.assertEqual(a.children(h),(x,y))
        self.assertEqual(a.encoding(h),A.canonical(R.encode(value)).encode());self.assertEqual(a.identity(h),Q.digest(value))
        self.assertIs(a.intern(a.resolve(h)),h) # independent of optional aliases
        self.assertIsNot(a.intern(True),a.intern(1))
        self.assertIs(a.compose(frozenset,(x,y)),a.compose(frozenset,(y,x,x)))
        with self.assertRaises(ValueError):a.compose(frozenset,(a.intern(True),a.intern(1)))
        with self.assertRaises(ValueError):a.compose(tuple,(I.Ref(x.slot),))
    def test_codec_randomized_and_bounded(self):
        r=random.Random(152);atoms=[None,True,False,1,2,-17,Fraction(3,2),'é','x"\n','你好']
        def gen(depth):
            if not depth or r.randrange(3)==0:return r.choice(atoms)
            children=[gen(depth-1) for _ in range(r.randrange(4))]
            return tuple(children) if r.randrange(2) else frozenset(children)
        for cap in (0,128,4096):
            a=C.Objects(10000,0,cap)
            for _ in range(150):
                v=gen(4);h=a.intern(v)
                self.assertEqual(a.encoding(h),A.canonical(R.encode(v)).encode())
                self.assertEqual(a.identity(h),Q.digest(v))
            self.assertLessEqual(a.wire_bytes,cap)
        a=C.Objects(1);x=a.intern(1)
        with self.assertRaises(I.ArenaFull):a.compose(tuple,(x,))
        self.assertEqual(a.resolve(x),1)
    def make(self,**kw):
        c=K.Capabilities({},{});return P.ReferencePopulation(c.handlers(),32,3,64,**kw)
    def test_construct_descriptor_and_live_projection(self):
        p=self.make();a=p.objects
        d=Q.descriptor('term',T.wrap(7));ref=a.compose(tuple,tuple(a.intern(x) for x in d));i=p.submit_ref(ref)
        self.assertEqual(i,Q.digest(d));self.assertEqual(p.submit(d),i)
        first=p.project((i,));self.assertIs(first,p.project((i,)))
        p.step(i);second=p.project((i,));self.assertNotEqual(first,second);self.assertEqual(first[0][Q.STATUS],'pending')
        self.assertEqual(second[0][Q.STATUS],'done');self.assertIs(first[0][Q.DESC],second[0][Q.DESC])
        p.records[i].public=(True,);x=p.project((i,))
        p.records[i].public=(1,);y=p.project((i,))
        self.assertFalse(R.same(x,y));self.assertEqual(y[0][Q.PUBLIC],(1,))
        p.records[i].status='pending';self.assertEqual(p.project((i,))[0][Q.STATUS],'pending')
    def test_dynamic_admission_checks_on_repeat(self):
        p=self.make();a=p.submit(Q.descriptor('term',T.wrap(1)))
        d=Q.descriptor('term',T.param('x'),options={'input_names':('x',)},deps=(a,),depth=2);i=p.submit(d)
        self.assertEqual(p.submit(d),i)
        p.max_depth=1
        with self.assertRaises(ValueError):p.submit(d)
        p.max_depth=3;old=p.handlers.pop('term')
        with self.assertRaises(ValueError):p.submit(d)
        p.handlers['term']=old;rec=p.records.pop(a)
        with self.assertRaises(ValueError):p.submit(d)
        p.records[a]=rec
        # Parent emission depth still checked even for admitted duplicate.
        with self.assertRaises(ValueError):p.submit_many((d,),parent=i)
        p.max_objects=2;before=tuple(p.records)
        with self.assertRaises(ValueError):p.submit_many((d,Q.descriptor('term',T.wrap(3))))
        self.assertEqual(tuple(p.records),before)
        good=Q.descriptor('term',T.wrap(4));bad=Q.descriptor('term',T.wrap(5),deps=('missing',))
        with self.assertRaises(ValueError):p.submit_many((good,bad))
        self.assertEqual(tuple(p.records),before)
    def test_exact_collision_and_fallback(self):
        p=self.make()
        a=Q.descriptor('term',T.param('x'),env={'x':True});b=Q.descriptor('term',T.param('x'),env={'x':1})
        with patch.object(p.objects,'identity',return_value='collision'):
            with self.assertRaises(ValueError):p.submit_many((a,b))
            self.assertFalse(p.records)
        # Use fresh runtime because the adversarial patched IDs are not
        # valid portable identities after the deliberate collision.
        for cap in (0,2,10000):
            p=self.make(object_cap=cap);q=Q.Population(K.Capabilities({},{}).handlers(),32,3,64)
            for x in (a,b,a):
                self.assertEqual(p.submit(x),q.submit(x))
            for i in p.records:p.step(i);q.step(i)
            self.assertEqual(p.events,q.events);self.assertTrue(R.same(p.snapshot(),q.snapshot()))
    def test_actual_symbolic_emission_and_dependency(self):
        p=self.make()
        x=T.var('x');desc=T.wrap(('term',Q.term_data(T.param('n')+1),T.wrap((T.wrap(('n',x)),)),(),(),frozenset(),1))
        q=T.image(x,T.integers(1,4),desc)
        emitter=p.submit(Q.descriptor('term',q,options={'emit':True}));p.step(emitter)
        ids=tuple(p.events[-1]['emitted']);self.assertEqual(len(ids),4)
        p.advance(p.max_steps,scope=ids);rows=p.project(ids)
        var=T.var('row');consumer=p.submit(Q.descriptor('term',T.total(var,T.param('rows'),var[Q.PUBLIC]),env={'rows':rows}))
        p.step(consumer);self.assertEqual(p.records[consumer].public,14)
        self.assertEqual(p.submit(p.records[consumer].spec),consumer)
        self.assertGreater(p.report()['counts']['static_validation_hits'],0)
    def test_template_preserves_portable_descriptor(self):
        p=self.make();q=T.param('x')*T.param('x')
        tpl=p.template('term',q,depth=1)
        for x in (True,1,2,3):
            d=p.bind(tpl,{'x':x});self.assertTrue(R.same(d,Q.descriptor('term',q,env={'x':x},depth=1)))
            i=p.submit(d);p.step(i);self.assertEqual(p.records[i].public,x*x)
        with self.assertRaises(ValueError):self.make().bind(tpl,{'x':1})
        # Bound template may outlive available new nodes; still exact wire.
        p.objects.cap=len(p.objects._rows)
        d=p.bind(tpl,{'x':999});self.assertTrue(R.same(d,Q.descriptor('term',q,env={'x':999},depth=1)))
    def test_actual_lane_prefix(self):
        from v152_experiment import frozen152,fixed,H,J,make_contexts,read,ROOT
        from v147_experiment import library
        from pathlib import Path
        f=frozen152();policy,name=fixed();g=f['groups'][0]
        f['task_templates']=True
        r=J.Population(make_contexts(g,f),tuple(f['arms']),f,library(),'round_robin',policy,name)
        assert r.advance(f['first_cap'])=='trial_cutoff'
        old=read(Path('runs/v151_development/old_positive_carry.json'))
        self.assertEqual(A.canonical(r.steps),A.canonical(old['steps'][:old['phases'][0]['step_end']]))
        self.assertEqual(A.canonical(r.pop.events),A.canonical(old['events'][:len(r.pop.events)]))
        self.assertGreater(r.pop.report()['counts']['composed_relations'],0)
if __name__=='__main__':unittest.main()
