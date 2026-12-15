"""V128 discovery, transfer and checked requirement discharge."""
import copy,unittest
from psolve import contracts as C,definitions as D,terms as T,reasoning as R,obligations as O,lemmas as L,synthesis as Y
from psolve.evaluate import witness_term

def example(ps,t,syms=None):
    return C.Example(O.FactContext(tuple(ps),L.symbols((*ps,t)) if syms is None else syms),(t,))

def examples(name):
    a,b,c,k=map(T.var,'abck');x,y,z,m=map(T.var,'xyzm')
    if name in ('minimum_support','unresolved_budget'):
        return (example((a<=b,b<=c,T.named('outer',T.named('inner',a<=c))),a<=c),)
    if name=='family_alignment':
        return (example((a<=b,T.wrap(True),b<=c),a<=c),example((2*y<=z-4,x+2<=2*y,T.wrap(True)),x+2<=z-4))
    if name=='guard_repair':
        return (example((a<=b,),k*a<=k*b),example((x<=y,),m*x<=m*y))
    if name=='strict_guard_repair':
        return (example((a<=b,b<=c),a<c),example((y<=z,x<=y),x<z))
    if name=='quantified_contract':
        S,U=map(T.var,'SU')
        return (example((T.named('train',T.forall(z,S,z<=b)),T.member(a,S),T.wrap(True)),a<=b,(('var','a'),('var','b'))),
                example((T.member(x,U),T.named('other',T.forall(k,U,k<=y))),x<=y,(('var','x'),('var','y'))))
    if name=='linked_sort':
        I,J=T.integers(0,10),T.integers(1,20)
        return (example((T.forall(z,I,z+0<=b),T.member(a,I)),a<=b,(('var','b'),)),
                example((T.member(x,J),T.forall(k,J,k+0<=y)),x<=y,(('var','y'),)))
    raise ValueError(name)

def select(name,obj='information'):
    d=C.descriptor(examples(name),limits=C.Limits(max_trials=1) if name=='unresolved_budget' else C.Limits(),repairs='repair' in name)
    return d,C.select(d,obj,1 if 'repair' in name else 0)

def transfer(name):
    p,q,r,h=map(T.var,'pqrh')
    if name=='family_alignment':return example((q+1<=r*2,p*p<=q+1),p*p<=r*2),(1,0)
    if name=='guard_repair':return example((p<=q,0<=h),h*p<=h*q),(0,1)
    if name=='quantified_contract':
        U=T.var('NewDomain');return example((T.member(p,U),T.named('renamed',T.forall(r,U,r<=q))),p<=q,(('var','p'),('var','q'))),(1,0)
    if name=='linked_sort':
        I=T.integers(-2,100);return example((T.member(p,I),T.forall(r,I,r+0<=q)),p<=q,(('var','q'),)),(1,0)
    raise ValueError(name)

class Contracts(unittest.TestCase):
    def test_tradeoff(self):
        d,r=select('minimum_support');s=C.select(d,'steps')
        self.assertEqual((r['score'],r['selected']['costs']['steps'],s['score'],s['selected']['costs']['information']),(1,2,1,2))
        for row in (r,s):
            C.verify_record(row['selected'])
            q=R.decode(row['query']);self.assertEqual(T.evaluate(q,{}),T.fast(q)({}))
            self.assertEqual(witness_term(R.decode(row['witness_query']),{})['witness'],R.decode(row['witness']))
    def test_alignment_and_transfer(self):
        _,r=select('family_alignment');self.assertEqual(r['score'],2)
        C.verify_record(r['selected']);e,ix=transfer('family_alignment')
        inv=D.dispatch([r['selected']['certificate']],e.context,ix)
        self.assertEqual(inv['status'],'proved');self.assertTrue(R.same(D.verify_invocation(inv['certificate'],inv['invocation']),e.outputs))
    def test_guard_is_not_a_fact(self):
        d,r=select('guard_repair');self.assertEqual(r['selected']['missing_count'],1)
        self.assertIsNone(C.select(d)['score']);C.verify_record(r['selected'])
        cert=r['selected']['certificate'];e,ix=transfer('guard_repair')
        self.assertEqual(D.dispatch([cert],e.context,ix)['status'],'proved')
        p,q,h=map(T.var,'pqh');bare=example((p<=q,),h*p<=h*q)
        self.assertEqual(C.discharge(cert,bare.context,bare.outputs,(0,None))['status'],'unresolved_requirement')
        self.assertEqual(D.dispatch([cert],bare.context,(0,))['status'],'no_applicable_contract')
        strengthened=example((p<=q,1<=h),h*p<=h*q)
        result=C.discharge(cert,strengthened.context,strengthened.outputs,(0,None))
        self.assertEqual(result['status'],'proved')
        facts=O.replay(strengthened.context,[O.Step.from_data(s) for s in result['steps']])
        self.assertTrue(R.same(tuple(facts[j] for j in result['results']),strengthened.outputs))
    def test_strictness(self):
        _,r=select('strict_guard_repair');self.assertEqual(r['selected']['missing_count'],1)
        C.verify_record(r['selected']);e=examples('strict_guard_repair')[0]
        self.assertEqual(D.dispatch([r['selected']['certificate']],e.context,(0,1))['status'],'no_applicable_contract')
    def test_quantified(self):
        _,r=select('quantified_contract');self.assertEqual(r['score'],2);self.assertEqual(r['selected']['costs']['steps'],2)
        C.verify_record(r['selected']);e,ix=transfer('quantified_contract');cert=r['selected']['certificate']
        self.assertEqual(D.dispatch([cert],e.context,ix)['status'],'proved')
        p,q,z,S,U=map(T.var,('p','q','z','S','U'))
        for bad in ((T.named('n',T.forall(z,S,z<=q)),T.member(p,U)),(T.named('n',T.forall(z,S,z<=z)),T.member(p,S))):
            self.assertEqual(D.dispatch([cert],example(bad,p<=q,(('var','p'),('var','q'))).context,(0,1))['status'],'no_applicable_contract')
    def test_linked_sort(self):
        _,r=select('linked_sort','work');self.assertEqual(r['selected']['costs']['information'],2);self.assertEqual(r['selected']['costs']['steps'],2)
        cert=r['selected']['certificate'];C.verify_record(r['selected']);e,ix=transfer('linked_sort')
        self.assertEqual(D.dispatch([cert],e.context,ix)['status'],'proved')
        p,q,z,S=map(T.var,'pqzS');bad=example((T.forall(z,S,z+0<=q),T.member(p,S)),p<=q,(('var','q'),))
        self.assertEqual(D.dispatch([cert],bad.context,(0,1))['status'],'no_applicable_contract')
    def test_tamper_and_budget(self):
        _,r=select('family_alignment');bad=copy.deepcopy(r['selected']);bad['roots']=[0]
        with self.assertRaises(ValueError):C.verify_record(bad)
        _,r=select('unresolved_budget');self.assertEqual(r['status'],'unresolved_budget')
if __name__=='__main__':unittest.main()
