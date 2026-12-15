"""V129 backward planning controls and independent proof replay."""
import json,unittest,copy
from pathlib import Path
from unittest.mock import patch
from psolve import planning as B,definitions as D,procedures as V,contracts as C,terms as T,reasoning as R,obligations as O,lemmas as L,proofopt as P,synthesis as Y,scoped as SC
from psolve.evaluate import witness_term
from test_contracts import select
from test_procedures import upper_source,mixed_source

def ctx(ps,targets=()):
    return O.FactContext(tuple(ps),L.symbols(tuple(ps)+tuple(targets)))

def definition(c):
    r=D.select(D.descriptor((c,),limits=D.Limits(max_steps=3)))
    assert r['certificates'],r['status']
    return D.GuardedDefinition.create(r['certificates'][0])

def libraries():
    scale=D.GuardedDefinition.create(select('guard_repair')[1]['selected']['certificate'])
    h=D.hole(0);sign=definition(D.Contract((1<=h,),(0<=h,)))
    # Direct and two-unname implementations of the same concrete result are
    # learned by V128 from the exact same example context, not handcrafted.
    d,r=select('minimum_support');short=C.select(d,'steps')
    trade=(D.GuardedDefinition.create(r['selected']['certificate']),D.GuardedDefinition.create(short['selected']['certificate']))
    upper=D.Library.from_data(json.loads(Path('runs/v128_development/contract_library.json').read_text()))
    upper_def=next(d for d in upper.definitions if len(d.procedure.code)==3 and any(op[0]=='instantiate_one' for op in d.procedure.code))
    return scale,sign,trade,upper_def

def case(name):
    s,sign,trade,upper=libraries();p,q,r,w,h,j=map(T.var,'pqrwhj');t=h*p<=h*q
    options=dict(planning=True,plan_direct=False)
    if name in ('recursive_guards','missing_guard','budget'):
        ps=(p<=q,T.named('hidden positive',1<=h)) if name!='missing_guard' else (p<=q,T.named('irrelevant',h<=0))
        return ctx(ps,(t,)),(t,),Y.Grammar(definitions=(s,sign),**options)
    if name=='shared_joint':
        u=h*r<=h*w
        return ctx((T.named('shared sign',0<=h),p<=q,r<=w),(t,u)),(t,u),Y.Grammar(definitions=(s,),**options)
    if name=='information_tradeoff':
        out=p<=r
        return ctx((p<=q,q<=r,T.named('new outer',T.named('new inner',out))),(out,)),(out,),Y.Grammar(definitions=trade,**options)
    if name=='cyclic_only':
        a,b=map(D.hole,range(2));c=D.Contract((a<=b,),(a<=b,))
        cyclic=D.GuardedDefinition.create(D.certify(c,V.Procedure(1,(),(0,))))
        return ctx((T.wrap(True),),(p<=q,)),(p<=q,),Y.Grammar(definitions=(cyclic,),**options)
    if name=='quantified_transfer':
        c=upper_source(13,2,('Fresh','member'),'new name')
        return c,(T.var(c.element)<=13,),Y.Grammar(definitions=(upper,),**options)
    if name=='prior_procedure_leaf':
        p0,_=V.from_program(mixed_source());c=ctx((T.named('old schema',0<=j),j<=h,p<=q),(t,))
        return c,(t,),Y.Grammar(definitions=(s,),procedures=(p0,),**options)
    raise ValueError(name)

def report(name,objective='steps'):
    c,ts,g=case(name);d=B.descriptor(c,ts,g,B.Limits(trials=1) if name=='budget' else B.Limits())
    return d,B.select(d,objective)

class Planning(unittest.TestCase):
    def test_recursive_guard_and_forward_ablation(self):
        c,ts,g=case('recursive_guards');d=B.descriptor(c,ts,g);r=B.select(d)
        self.assertEqual(r['score'],3)
        self.assertEqual([s['operation'] for s in r['bundle']['steps']],['unname','algebra','algebra'])
        self.assertTrue(R.same(P.verify_bundle(r['bundle']),ts))
        goal=Y.Goal(c,'fact',ts[0]);base=Y.synthesize(goal,{},g.without('planning'),max_depth=1)
        self.assertEqual(base.status,'no_program_within_depth')
        for g0 in (g,Y.Grammar(definitions=g.definitions,planning=True,plan_direct=False,information=True,incremental=True,optimize_proofs=True)):
            sol=Y.synthesize(goal,{},g0,max_depth=1);self.assertEqual(sol.path,(('plan',0),));self.assertTrue(R.same(sol.program.run(),ts[0]))
            st=Y.replay_path(c,sol.path,Y.goal_grammar(goal,g0))
            if st.scope:SC.verify_snapshot(st.scope.snapshot())
        self.assertEqual(Y.Grammar.from_data(g.to_data()).to_data(),g.to_data())
    def test_shared_joint(self):
        c,ts,g=case('shared_joint');r=B.select(B.descriptor(c,ts,g))
        singles=[B.select(B.descriptor(c,(t,),g)) for t in ts]
        self.assertEqual(r['score'],3);self.assertEqual(sum(s['score'] for s in singles),4)
        self.assertTrue(R.same(P.verify_bundle(r['bundle']),ts))
        self.assertGreaterEqual(r['stats']['archive']['frontier_size'],1)
        self.assertGreater(r['stats']['leaf_cache_hits'],0)
    def test_information_tradeoff(self):
        d,r=report('information_tradeoff');s=B.select(d,'information')
        self.assertEqual(r['score'],1);self.assertEqual(s['score'],1);self.assertEqual(s['bundle']['costs']['steps'],2)
        for x in (r,s):
            q=R.decode(x['query']);self.assertEqual(T.evaluate(q,{}),T.fast(q)({}))
            self.assertTrue(R.same(witness_term(R.decode(x['witness_query']),{})['witness'],R.decode(x['witness'])))
    def test_missing_and_cyclic(self):
        for n in ('missing_guard','cyclic_only'):
            _,r=report(n);self.assertEqual(r['status'],'no_plan_in_grammar');self.assertIsNone(r['bundle'])
        self.assertGreater(report('cyclic_only')[1]['stats']['cycle_rejections'],0)
    def test_quantified_bound(self):
        c,ts,g=case('quantified_transfer');_,r=report('quantified_transfer')
        self.assertEqual(r['score'],3);self.assertTrue(R.same(P.verify_bundle(r['bundle']),ts))
        result=Y.synthesize(Y.Goal(c),{},g,max_depth=1)
        self.assertEqual(result.status,'proved_bound');self.assertEqual(result.path,(('plan',0),));self.assertTrue(result.certificate.verify(c,{}))
    def test_prior_procedure(self):
        _,r=report('prior_procedure_leaf');self.assertEqual(r['score'],3)
        self.assertGreater(r['stats']['leaf_proofs'],0);P.verify_bundle(r['bundle'])
    def test_budget_and_tampering(self):
        _,r=report('budget');self.assertEqual(r['status'],'unresolved_budget')
        c,ts,g=case('recursive_guards');r=B.select(B.descriptor(c,ts,g,available=(0,)))
        self.assertIsNone(r['bundle'])
        d,r=report('recursive_guards');self.assertTrue(B.verify_report(d,r))
        forged=copy.deepcopy(r);forged['calls'][-1]['result']=0
        with self.assertRaises(ValueError):B.verify_report(d,forged)
        bad=copy.deepcopy(r['bundle']);bad['dependencies']=[]
        with self.assertRaises(ValueError):P.verify_bundle(bad)
        with patch.object(B.Planner,'__init__',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError),patch.object(V.Procedure,'expand',side_effect=AssertionError):
            P.verify_bundle(r['bundle'])
    def test_direct_guard(self):
        s,_,_,_=libraries();p,q,h=map(T.var,'pqh');t=h*p<=h*q;c=ctx((1<=h,p<=q),(t,))
        g=Y.Grammar(definitions=(s,),planning=True)
        r=B.select(B.descriptor(c,(t,),g));self.assertEqual(r['score'],2);P.verify_bundle(r['bundle'])
        self.assertIsNone(B.select(B.descriptor(c,(t,),g.without('plan_direct')))['score'])
    def test_deferred_budget_does_not_block_forward_path(self):
        from psolve import spaces as S
        p,q=map(T.var,'pq');t=p<=q;c=ctx((T.named('root',t),),(t,))
        g=Y.Grammar(planning=True)
        with patch.object(B,'program',side_effect=S.SearchIncomplete('test budget')):
            r=Y.synthesize(Y.Goal(c,'fact',t),{},g,max_depth=1)
            self.assertEqual(r.status,'proved_fact');self.assertEqual(r.path,(('unname',0,0),))
            r=Y.synthesize(Y.Goal(c,'fact',q<=p),{},g,max_depth=1)
            self.assertEqual(r.status,'budget_exhausted')
    def test_explicit_sort_link(self):
        p,q=map(T.var,'pq');I=T.integers(0,10);t=p<=q
        # Build the typed rewrite/instantiate contract discovered in V128.
        cert=select('linked_sort','work')[1]['selected']['certificate']
        z=T.var('bound');c=O.FactContext((T.forall(z,I,z+0<=q),T.member(p,I)),(('var','q'),))
        g=Y.Grammar(definitions=(D.GuardedDefinition.create(cert),),planning=True,plan_direct=False)
        r=B.select(B.descriptor(c,(t,),g));self.assertEqual(r['score'],2)
        self.assertEqual(r['bundle']['dependencies'],[0,1]);P.verify_bundle(r['bundle'])
        self.assertIsNone(B.select(B.descriptor(c,(t,),g,available=(0,)))['bundle'])
if __name__=='__main__':unittest.main()
