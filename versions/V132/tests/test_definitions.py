"""V127 contract-directed abstract definition search and guarded invocation."""
import copy,json,unittest
from pathlib import Path
from unittest.mock import patch
from psolve import definitions as D,procedures as V,terms as T,reasoning as R,obligations as O,lemmas as L,synthesis as Y,scoped as C,spaces as S
from psolve.evaluate import witness_term

def contracts(family):
    a,b,c,d=map(D.hole,range(4));A=a<=b;B=c<=d
    def nest(x,start):
        for i in range(start,start+3):x=D.named(i,x)
        return x
    if family in ('mixed_contract','budget'):return (D.Contract((D.named(0,a<=b),b<=c),(a<=c,)),)
    if family=='independent_vs_shared':return (D.Contract((nest(A,0),nest(B,3),nest(A&B,0)),(A,B)),)
    if family=='direct_or_wrapped':return (D.Contract((A,D.named(0,A)),(A,)),D.Contract((D.named(0,A),A),(A,)))
    if family=='work_information_trade':return (D.Contract((a<=b,b<=c,D.named(0,D.named(1,a<=c))),(a<=c,)),)
    if family=='equation_rewrite':return (D.Contract((a+0<=b,),(a<=b,)),)
    if family=='strictness_guard':return (D.Contract((a<=b,b<=c),(a<c,)),)
    raise ValueError(family)
def data(name,depth=2,**kwargs):return D.descriptor(contracts(name),limits=D.Limits(max_steps=depth,**kwargs))
def concrete(ps,typed=True):return O.FactContext(ps,L.symbols(ps) if typed else ())
def selected(r):return V.Procedure.from_data(r['selected'])
def invoke(r,c,ix):return D.dispatch(r['certificates'],c,ix)
def transfer(name):
    x,y,z,w=map(T.var,'xyzw')
    if name=='mixed_contract':
        return concrete((T.wrap(True),2*y<=z-4,T.named('fresh',x+2<=2*y))),(2,1),(x+2<=z-4,)
    if name=='independent_vs_shared':
        def n(t,start):
            for i in range(start,start+3):t=T.named('new_'+str(i),t)
            return t
        A=x<=y;B=z<=w
        return concrete((T.wrap(True),n(B,3),n(A&B,0),n(A,0))),(3,1,2),(A,B)
    if name=='equation_rewrite':
        return concrete((T.wrap(True),(x*y+3)+0<=z-4)),(1,),((x*y+3)<=z-4,)
    raise ValueError(name)

class Definitions(unittest.TestCase):
    def test_direct_symbolic_search_not_concrete_synthesis(self):
        with patch.object(Y,'synthesize',side_effect=AssertionError),patch.object(V,'from_program',side_effect=AssertionError),patch.object(V.Procedure,'expand',side_effect=AssertionError):
            r=D.select(data('mixed_contract'))
        self.assertEqual(r['status'],'optimal_within_grammar');self.assertEqual(r['score'],2)
        self.assertEqual([s[0] for s in selected(r).code],['unname','algebra'])
        q=R.decode(r['query']);w=R.decode(r['witness_query'])
        self.assertEqual(T.evaluate(q,{}),T.fast(q)({}));self.assertEqual(witness_term(w,{})['witness'],R.decode(r['witness']))
        c,ix,out=transfer('mixed_contract');a=invoke(r,c,ix)
        self.assertEqual(a['status'],'proved');self.assertTrue(R.same(D.verify_invocation(a['certificate'],a['invocation']),out))

    def test_guarded_grammar_transfer_and_ablation(self):
        r=D.select(data('mixed_contract'));c,ix,targets=transfer('mixed_contract')
        lib=D.Library.from_certificates(r['certificates'])
        self.assertEqual(D.Library.from_data(json.loads(json.dumps(lib.to_data()))).to_data(),lib.to_data())
        for g in (Y.Grammar(definitions=lib.definitions),Y.Grammar(definitions=lib.definitions,information=True,incremental=True,optimize_proofs=True)):
            q=Y.synthesize(Y.Goal(c,'fact',targets[0]),{},g,max_depth=1)
            self.assertEqual(q.path,((lib.definitions[0].name,0,*ix),));self.assertEqual(len(q.program.steps),2)
            self.assertTrue(R.same(q.program.run(),targets[0]));self.assertEqual(Y.Grammar.from_data(g.to_data()).to_data(),g.to_data())
            self.assertFalse(g.without('algebra').definitions)
            self.assertEqual(Y.synthesize(Y.Goal(c,'fact',targets[0]),{},g.without('definition'),max_depth=1).status,'no_program_within_depth')
        # Guard is stronger than merely observing both named/comparison tags.
        x,y,z,w=map(T.var,'xyzw');bad=concrete((T.named('s',x<=y),w<=z))
        self.assertEqual(invoke(r,bad,(0,1))['status'],'no_applicable_contract')
        self.assertEqual(invoke(r,concrete(c.premises,False),ix)['status'],'no_applicable_contract')

    def test_joint_shared_definition(self):
        r=D.select(data('independent_vs_shared',5));self.assertEqual(r['score'],5)
        self.assertEqual(r['certificates'][0]['dependencies'],[2])
        c,ix,targets=transfer('independent_vs_shared');out=invoke(r,c,ix)
        self.assertEqual(len(out['invocation']['steps']),5);self.assertTrue(R.same(D.verify_invocation(out['certificate'],out['invocation']),targets))
        lib=D.Library.from_certificates(r['certificates']);g=Y.Grammar(definitions=lib.definitions,information=True,incremental=True,optimize_proofs=True)
        s=Y.initial(c,g);ch=Y.apply_action(s,(lib.definitions[0].name,0,*ix),g)
        self.assertNotIn(O.key(targets[1]),ch.keys);C.verify_snapshot(ch.scope.snapshot())
        self.assertEqual(len(ch.scope.graph.steps),4)

    def test_trade_off_and_projected_contract(self):
        d=data('work_information_trade');c=contracts('work_information_trade')[0]
        a,b,w=(D.select(d,obj) for obj in ('steps','information','work'))
        self.assertEqual((a['score'],b['score'],w['score']),(1,1,2))
        self.assertEqual(a['certificates'][0]['dependencies'],[0,1]);self.assertEqual(b['certificates'][0]['dependencies'],[2])
        self.assertEqual(D.select(d,available=(2,))['score'],2)
        self.assertIsNone(D.select(d,available=(0,))['score'])
        eq=D.equivalent_on(c,selected(a),selected(b))
        D.verify_certificate(eq['left']);D.verify_certificate(eq['right'])
        roots,proj=D.project(c,selected(b));self.assertEqual(roots,(2,))
        x,z=map(T.var,'xz');context=concrete((T.named('outer',T.named('inner',x<=z)),))
        out=D.invoke(proj,context,(0,));self.assertTrue(R.same(R.decode(out['outputs']),(x<=z,)))

    def test_portfolio_coverage_and_nontrivial_guards(self):
        d=data('direct_or_wrapped',1);self.assertEqual(D.select(d,'coverage')['score'],1)
        self.assertIsNone(D.select(d,min_coverage=2)['score'])
        p=D.portfolio(d);self.assertEqual(R.decode(p['score']),(2,0,0))
        self.assertEqual(len(p['selected']),2)
        x,y=map(T.var,'xy');A=x<=y
        for ps in ((A,T.named('new',A)),(T.named('new',A),A)):
            ans=D.dispatch(p['certificates'],concrete(ps),(0,1));self.assertEqual(ans['status'],'proved')
            self.assertTrue(R.same(R.decode(ans['invocation']['outputs']),(A,)))
        a,b,c=map(D.hole,range(3));A=a<=b;B=b<=c
        cs=(D.Contract((D.named(0,A),D.named(1,D.named(2,B))),(A,)),
            D.Contract((D.named(1,D.named(2,B)),D.named(0,A)),(A,)))
        p=D.portfolio(D.descriptor(cs,limits=D.Limits(max_steps=1)))
        self.assertEqual(R.decode(p['score']),(2,2,2));self.assertEqual(len(p['selected']),2)

    def test_ambiguous_overlapping_contracts(self):
        a,b,c=map(D.hole,range(3));A=a<=b;B=b<=c
        c1=D.Contract((A,B),(A,));c2=D.Contract((A,B),(B,))
        certs=(D.certify(c1,V.Procedure(2,(),(0,))),D.certify(c2,V.Procedure(2,(),(1,))))
        x,y,z=map(T.var,'xyz')
        self.assertEqual(D.dispatch(certs,concrete((x<=y,y<=z)),(0,1))['status'],'ambiguous_contract')

    def test_equation_rewrite_and_explicit_congruence(self):
        r=D.select(data('equation_rewrite',1),'work');self.assertEqual(r['score'],2)
        self.assertEqual(selected(r).code[0][0],'rewrite')
        c,ix,targets=transfer('equation_rewrite');ans=invoke(r,c,ix);self.assertTrue(R.same(D.verify_invocation(ans['certificate'],ans['invocation']),targets))
        a,b,c=map(D.hole,range(3));contract=D.Contract((a+1<=c,a==b),(b+1<=c,))
        r=D.select(D.descriptor((contract,),limits=D.Limits(max_steps=1),operations=('explicit_rewrite',)))
        self.assertEqual(r['score'],1);self.assertEqual(selected(r).code[0][0],'explicit_rewrite')
        eq=D.Contract((a==b,b==c),(a==c,))
        r=D.select(D.descriptor((eq,),limits=D.Limits(max_steps=1)))
        self.assertEqual(r['score'],1);self.assertEqual(selected(r).code[0][0],'equation')

    def test_imported_schemas_create_unrequested_intermediates(self):
        a,b,c,d=map(D.hole,range(4));contract=D.Contract((a<=b,b<=c,c<=d),(a<=d,))
        path=Path('runs/v126_development/procedure_library.json')
        old=V.Library.from_data(json.loads(path.read_text()));lib=V.Library((old.procedures[0],))
        limits=D.Limits(max_steps=2,max_premises=2)
        baseline=D.select(D.descriptor((contract,),limits=limits,operations=('algebra',)))
        self.assertEqual(baseline['status'],'no_definition_in_grammar')
        imported=D.select(D.descriptor((contract,),library=lib,limits=limits,operations=('algebra',)))
        explicit=D.select(D.descriptor((contract,),intermediates=(a<=c,),limits=limits,operations=('algebra',)))
        self.assertEqual(imported['score'],2);self.assertEqual(explicit['score'],2)
        D.verify_certificate(imported['certificates'][0])

    def test_bounded_failure_and_invalid_contract(self):
        self.assertEqual(D.select(data('strictness_guard'))['status'],'no_definition_in_grammar')
        limited=D.select(data('budget',2,max_states=1));self.assertEqual(limited['status'],'unresolved_budget')
        self.assertFalse(limited['stats']['complete_within_grammar'])
        a,b=map(D.hole,range(2))
        with self.assertRaises(ValueError):D.Contract((a<=a,),(a<=b,))
        with self.assertRaises(ValueError):D.Contract((T.var('x')<=a,),(a<=a,))
        with self.assertRaises(ValueError):D.Contract((T.forall(T.var('x'),T.integers(0,3),a<=a),),(a<=a,))

    def test_certificate_and_invocation_tamper(self):
        r=D.select(data('mixed_contract'));cert=r['certificates'][0]
        for field,v in [('costs',dict(steps=True,work=5,information=2)),('dependencies',[1]),('symbolic_trace',R.encode(()))]:
            bad=copy.deepcopy(cert);bad[field]=v
            with self.assertRaises(ValueError):D.verify_certificate(bad)
        c,ix,out=transfer('mixed_contract');result=D.invoke(cert,c,ix)
        for field,v in [('results',[0]),('outputs',R.encode((T.wrap(True),))),('indices',[1,2])]:
            bad=copy.deepcopy(result);bad[field]=v
            with self.assertRaises(ValueError):D.verify_invocation(cert,bad)
        with patch.object(D.DefinitionSpace,'__init__',side_effect=AssertionError):
            D.verify_certificate(cert);D.verify_invocation(cert,result)

if __name__=='__main__':unittest.main()
