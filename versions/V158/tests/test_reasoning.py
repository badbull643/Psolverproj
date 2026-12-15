"""V116 development tests; no held-out problems or supplied answer rules."""
import copy
import itertools
import json
import random
import unittest
from fractions import Fraction
from psolve import terms as T, termops as S, reasoning as R
from psolve.unbsearch import Bounder


class Substitution(unittest.TestCase):
    def test_capture(self):
        x, y = T.var('x'), T.var('y')
        source = T.forall(y, T.integers(1, 1), x == y)
        inst = T.substitute(source, 'x', y)
        self.assertEqual(T.free_vars(inst), {'y'})
        self.assertFalse(T.evaluate(inst, {'y': 2}))
        self.assertFalse(T.fast(inst)({'y': 2}))

    def test_scope_of_domain(self):
        x = T.var('x')
        source = T.forall(x, T.integers(1, x), x <= 3)
        inst = T.substitute(source, 'x', 4)
        self.assertFalse(T.evaluate(inst, {}))
        self.assertEqual(T.free_vars(inst), set())

    def test_simultaneous(self):
        x, y = T.var('x'), T.var('y')
        self.assertEqual(T.evaluate(T.substitute_many(10*x+y, {'x': y, 'y': x}), {'x':2,'y':3}), 32)

    def test_shadowing_and_fresh_names(self):
        x, y, fresh = T.var('x'), T.var('y'), T.var('_fresh0')
        source = T.forall(y,T.integers(1,2),T.exists(y,T.integers(1,y), x+fresh==y))
        inst = T.substitute(source,'x',y)
        for a,b in itertools.product(range(4),repeat=2):
            self.assertEqual(T.evaluate(inst,{'y':a,'_fresh0':b}),T.evaluate(source,{'x':a,'_fresh0':b}))


class ProofObjects(unittest.TestCase):
    def test_instance_roundtrip(self):
        a,b,s,n = map(T.var, ('a','b','S','n'))
        d = R.apply('instantiate', T.forall(a,s,T.forall(b,s,a<=b+n)), b, n)
        self.assertTrue(d.verify())
        self.assertTrue(R.same(d.conclusion, b<=n+n))
        self.assertTrue(R.same(d.premises[1], T.member(b,s)))
        self.assertTrue(R.same(d.premises[2], T.member(n,s)))
        restored = R.Derivation.from_data(json.loads(json.dumps(d.to_data())))
        self.assertTrue(restored.verify())
        damaged = copy.deepcopy(d.to_data()); damaged['conclusion'] = R.encode(T.wrap(True))
        self.assertFalse(R.Derivation.from_data(damaged).verify())
        damaged = copy.deepcopy(d.to_data()); damaged['premises'] = R.encode(())
        self.assertFalse(R.Derivation.from_data(damaged).verify())

    def test_composed_proof_objects(self):
        a,b,s,n=map(T.var,('a','b','S','n'))
        source=T.forall(a,s,T.forall(b,s,a<=b))
        proc=R.instantiation_procedure((n,n))
        restored=R.decode(json.loads(json.dumps(R.encode(proc))))
        trace=restored.run(source)
        self.assertEqual(len(trace),2)
        self.assertTrue(all(step.verify() for step in trace))
        final=R.apply('instantiate',source,n,n)
        self.assertTrue(R.same(trace[-1].conclusion,final.conclusion))
        self.assertTrue(R.decode(R.encode(final)).verify())
        self.assertTrue(R.same(R.decode(R.encode(R.INSTANTIATE_ONE)),R.INSTANTIATE_ONE))

    def test_opaque_refused(self):
        with self.assertRaises(TypeError): R.encode(T.opaque(lambda x:x, T.var('x')))
        v = T.wrap(frozenset((Fraction(1,3), Fraction(2,3))))
        self.assertTrue(R.same(v,R.decode(R.encode(v))))


class Bounds(unittest.TestCase):
    def test_zero(self):
        x=T.var('x')
        self.assertIsNone(Bounder('x',None,0%x==0).limit({},1))
        s=T.var('S'); d=T.subsets(T.integers(1,None),2)
        self.assertIsNone(S.SetReduction('S',d,T.forall(x,s,0%x==0)).decide({}))
        self.assertTrue(T.fast(T.exists(s,d,T.forall(x,s,0%x==0)))({}))

    def test_large_exact(self):
        x=T.var('x'); n=2**100+17
        self.assertEqual(Bounder('x',None,3*x<=3*n).limit({},1),n)
        self.assertEqual(Bounder('x',None,n%x==0).limit({},1),n)
        self.assertIsNone(Bounder('x',None,x**-2==1).limit({},1))

    def test_polynomial_bounds(self):
        x=T.var('x'); count=0
        for a,b,c in itertools.product(range(-3,4),range(-3,4),range(1,5)):
            term=(a*x+b)%(x*x+c)==0
            limit=Bounder('x',None,term).limit({},1)
            if limit is not None:
                count += 1
                self.assertTrue(all(not T.fast(term)({'x':n}) for n in range(max(1,limit+1),max(1,limit+1)+40)))
        self.assertGreater(count,100)

    def test_universal_not_truncated(self):
        x=T.var('x')
        self.assertFalse(T.fast(T.forall(x,T.integers(1,None),x<=3))({}))


class Filtering(unittest.TestCase):
    def test_vector_exactness(self):
        x=T.var('x'); rng=random.Random(116)
        for _ in range(200):
            a,b,c=(rng.randint(-20,20) for _ in range(3)); c=c or 1
            t=(((a*x+b)**2)%c == 0) & ((x//c)+((x<0)+(x<0)) <= 5)
            expected=[n for n in range(-30,31) if T.evaluate(t,{'x':n})]
            self.assertEqual(S.filter_range([t],{},'x',-30,30),expected)
        t=((x+2**70)%7)==0
        self.assertEqual(S.filter_range([t],{},'x',-10,10),[n for n in range(-10,11) if (n+2**70)%7==0])

    def test_guard_short_circuit(self):
        x=T.var('x'); t=(x==0) | (1%x==0)
        self.assertEqual(S.filter_range([t],{},'x',-3,3),[-1,0,1])


class Reduction(unittest.TestCase):
    def test_bound_and_known_member(self):
        x,y,s,n=map(T.var,('x','y','S','n'))
        d=T.subsets(T.integers(1,None),3)
        cond=T.member(n,s)&T.forall(x,s,T.forall(y,s,T.forall(T.var('z'),s,(y*T.var('z'))%x==0)))
        red=S.SetReduction('S',d,cond)
        self.assertTrue(red.ok)
        self.assertTrue(all(p.verify() for p in red.instances))
        self.assertFalse(red.decide({'n':1}))
        self.assertTrue(red.decide({'n':4}))
        self.assertTrue(S.DERIVATIONS)
        self.assertTrue(all(R.Derivation.from_data(p).verify() for p in S.DERIVATIONS))

    def test_fresh_element_collision(self):
        x,s,outer=map(T.var,('x','S','_e0'))
        d=T.subsets(T.integers(1,None),2)
        c=T.forall(x,s,(x<=3)&(x!=outer))
        r=S.SetReduction('S',d,c)
        self.assertNotIn('_e0',r.elements)
        self.assertTrue(r.decide({'_e0':2}))

    def test_empty_set(self):
        x,s=map(T.var,('x','S'))
        d=T.subsets(T.integers(1,None),0)
        self.assertTrue(S.SetReduction('S',d,T.forall(x,s,x<0)).decide({}))
        self.assertEqual(list(T.evaluate(d,{})),[frozenset()])

    def test_finite_oracle_differential(self):
        x,y,s=map(T.var,('x','y','S'))
        # Explicit finite upper bound ensures the independent enumeration is complete.
        for k,upper,offset in itertools.product(range(1,4),range(1,6),range(0,3)):
            c=T.forall(x,s,x<=upper)&T.forall(x,s,T.forall(y,s,(x+y+offset)%3!=0))
            r=S.SetReduction('S',T.subsets(T.integers(1,None),k),c)
            expected=any(T.evaluate(c,{'S':frozenset(t)}) for t in itertools.combinations(range(1,upper+1),k))
            self.assertEqual(r.decide({}),expected)


if __name__=='__main__': unittest.main()
