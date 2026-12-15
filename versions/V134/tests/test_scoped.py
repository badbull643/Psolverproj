"""V124 stable scoped proof references, isolation and ordinary information queries."""
import copy,json,unittest
from unittest.mock import patch
from psolve import scoped as C, information as I, egraph as G, terms as T, reasoning as R, obligations as O, synthesis as Y, lemmas as L, spaces as S, macros as M
from psolve.evaluate import witness_term
from test_information import ctx
from test_lemmas import train
from test_equivalence import train as eqtrain

def gr(requests=(),lemmas=None,rewrites=None,**kw):
    return Y.Grammar(lemmas=train()[0] if lemmas is None else lemmas,rewrites=eqtrain()[0] if rewrites is None else rewrites,
                     information=True,incremental=True,requests=requests,**kw)

def select(state,grammar,target):
    for a in Y.operands(state,grammar):
        child=Y.apply_action(state,a,grammar)
        if child is not None and R.same(child.facts[-1],target):return a,child
    raise AssertionError('no requested transition')

class Scoped(unittest.TestCase):
    def test_carries_nodes_proofs_and_stable_references(self):
        a,b,c,d=map(T.var,'abcd')
        context=ctx((a<=b,c<=d,T.named('join',b==c)));grammar=gr((a<=d,))
        root=Y.initial(context,grammar);baseline=root.scope.ready();snap=root.scope.snapshot()
        with patch.object(G.Graph,'__init__',side_effect=AssertionError('graph was rebuilt')):
            child=Y.apply_action(root,('unname',2,0),grammar)
            act,done=select(child,grammar,a<=d)
            self.assertEqual(act[0],'information')
        self.assertEqual(root.scope.snapshot(),snap)
        self.assertEqual(child.scope.refs[:len(root.scope.refs)],root.scope.refs)
        self.assertEqual(done.scope.refs[:len(child.scope.refs)],child.scope.refs)
        self.assertTrue(all(x is y for x,y in zip(baseline.nodes,child.scope.graph.nodes)))
        self.assertTrue(all(R.same(x,y) for x,y in zip(child.scope.ready().facts,done.scope.graph.facts)))
        self.assertEqual(done.scope.metrics()['graph_constructions'],1)
        self.assertGreater(done.scope.metrics()['proof_step_reuses'],0)
        self.assertTrue(R.same(done.scope.program(len(done.facts)-1).run(),a<=d))

    def test_sibling_equality_does_not_leak(self):
        a,b,c,d,x,y=map(T.var,'abcdxy');ps=(a<=b,c<=d,T.named('join',b==c),T.named('unrelated',x==y))
        grammar=gr((a<=d,));root=Y.initial(ctx(ps),grammar)
        left=Y.apply_action(root,('unname',2,0),grammar);right=Y.apply_action(root,('unname',3,0),grammar)
        _,done=select(left,grammar,a<=d)
        self.assertTrue(R.same(done.facts[-1],a<=d))
        self.assertFalse(any(r[0][3]==O.key(a<=d) for r in right.scope.catalog()))
        self.assertFalse(any(r[0][3]==O.key(a<=d) for r in root.scope.catalog()))
        self.assertEqual(right.scope.snapshot()['obligations'][0]['status'],'open')
        with self.assertRaises(ValueError):right.scope.accept_program(done.scope.program(len(done.facts)-1),a<=d)
        self.assertTrue(C.verify_snapshot(left.scope.snapshot())['unions'])
        C.verify_snapshot(right.scope.snapshot())

    def test_candidate_catalogue_does_not_publish_unselected_facts(self):
        a,b,c=map(T.var,'abc');context=ctx((a<=b+0,b<=c));grammar=gr((a<=c,))
        state=Y.initial(context,grammar);snap=state.scope.snapshot()
        cat=state.scope.catalog()
        self.assertTrue(any(r[0][3]==O.key(a<=c) for r in cat))
        self.assertEqual(state.scope.snapshot(),snap)
        self.assertEqual(state.scope.snapshot()['obligations'][0]['status'],'open')
        self.assertFalse(any(R.same(t,a<=c) for t in state.scope.graph.facts))
        _,done=select(state,grammar,a<=c)
        self.assertEqual(done.scope.snapshot()['obligations'][0]['status'],'exact')

    def test_delayed_typing_promotes_pending_facts_only_in_branch(self):
        a,b,c,d=map(T.var,'abcd');D=T.integers(-10,10)
        context=O.FactContext((a<=b,c<=d,b==c,T.named('type',T.member(a,D)),*(T.member(t,D) for t in (b,c,d))))
        grammar=gr((a<=d,));root=Y.initial(context,grammar)
        self.assertIn(0,root.scope.pending);self.assertNotIn(0,root.scope.typed)
        self.assertEqual(root.scope.snapshot()['obligations'][0]['status'],'untyped')
        child=Y.apply_action(root,('unname',3,0),grammar);self.assertIn(0,child.scope.typed);self.assertNotIn(0,child.scope.pending)
        self.assertIn(0,root.scope.pending)
        _,done=select(child,grammar,a<=d)
        p=done.scope.program(len(done.facts)-1);self.assertTrue(R.same(p.run(),a<=d))
        self.assertTrue(any(st.operation=='unname' for st in p.steps))
        self.assertTrue(any(st.operation=='algebra_typed' for st in p.steps))

    def test_unchanged_graph_skips_saturation(self):
        a,b=map(T.var,'ab');context=ctx((a+0<=b,T.named('irrelevant',T.wrap(True))))
        grammar=gr();root=Y.initial(context,grammar);parent=root.scope.ready();self.assertEqual(root.scope.metrics()['saturation_runs'],1)
        child=Y.apply_action(root,('unname',1,0),grammar)
        with patch.object(G.Graph,'saturate',side_effect=AssertionError('unchanged graph saturated again')):
            self.assertEqual(child.scope.ready().snapshot()['nodes'],parent.snapshot()['nodes']);child.scope.catalog()
        self.assertEqual(child.scope.metrics()['saturation_runs'],1)
        self.assertGreater(child.scope.metrics()['saturation_skips'],0)

    def test_scope_snapshot_queries_proof_cost_and_obligation_status(self):
        a,b,c=map(T.var,'abc');context=ctx((a<=b,b==c,T.named('alias',a<=c)));grammar=gr((a<=c,))
        root=Y.initial(context,grammar);snapshot=root.scope.snapshot()
        self.assertEqual(snapshot['obligations'][0]['status'],'class_available')
        self.assertTrue(T.fast(C.open_query(snapshot))({}))
        child=Y.apply_action(root,('unname',2,0),grammar);snap=child.scope.snapshot()
        self.assertEqual(snap['obligations'][0]['status'],'exact')
        rows=R.decode(snap['rows']);r0,r1=rows[0],rows[-1]
        self.assertEqual(r0[2],r1[2]);self.assertEqual((r0[3],r1[3]),(0,1))
        self.assertEqual((r0[4],r1[4]),((0,),(2,)))
        for q in (C.fact_query(snap),C.open_query(snap),C.minimum_query(snap,r0[2])):
            q=R.decode(json.loads(json.dumps(R.encode(q))))
            self.assertEqual(T.evaluate(q,{}),T.fast(q)({}))
        self.assertEqual(T.evaluate(C.minimum_query(snap,r0[2]),{}),0)
        self.assertFalse(T.fast(C.open_query(snap))({}))
        self.assertEqual(C.verify_snapshot(snap)['visible_facts'],4)
        for kind in ('ref','class','cost','obligation','proof'):
            bad=copy.deepcopy(snap)
            if kind=='ref':bad['visible_refs'][-1]=9999
            elif kind=='class':bad['classes'][0]['facts'].append(999)
            elif kind=='cost':
                rows=list(R.decode(bad['rows']));r=list(rows[-1]);r[3]=999;rows[-1]=tuple(r);bad['rows']=R.encode(tuple(rows))
            elif kind=='obligation':bad['obligations'][0]['status']='open'
            else:bad['graph']['steps'][-1]['premises']=[999]
            with self.assertRaises((ValueError,KeyError,IndexError)):C.verify_snapshot(bad)

    def test_portable_synthesis_and_independent_kernel(self):
        a,b,c,d=map(T.var,'abcd');goal=Y.Goal(ctx((a<=b,c<=d,T.named('join',b==c))),'fact',a<=d)
        grammar=gr();r=Y.synthesize(goal,{},grammar,max_depth=2)
        self.assertEqual(r.status,'proved_fact')
        q=R.decode(json.loads(json.dumps(R.encode(r.query))))
        self.assertTrue(T.fast(q)({}));self.assertTrue(T.evaluate(q,{}));self.assertEqual(witness_term(q,{})['witness'][0],r.path)
        p=O.Program.from_data(json.loads(json.dumps(r.program.to_data())))
        st=Y.replay_path(goal.context,r.path,Y.goal_grammar(goal,grammar));snap=st.scope.snapshot()
        with patch.object(G.Graph,'saturate',side_effect=AssertionError),patch.object(C.Scope,'catalog',side_effect=AssertionError):
            self.assertTrue(R.same(p.run(),goal.target));C.verify_snapshot(snap)
        self.assertEqual(Y.Grammar.from_data(grammar.to_data()).to_data(),grammar.to_data())
        self.assertFalse(grammar.without('incremental').incremental)

    def test_macro_and_equation_actions_share_kernel_store(self):
        a,b,c=map(T.var,'abc')
        m=M.Macro(1,(('unname',0,0),('conjunct',1,0)))
        context=ctx((T.named('pair',(a<=b)&(b<=c)),),c)
        grammar=gr((a<=b,),macros=(m,))
        st=Y.initial(context,grammar);child=Y.apply_action(st,(m.name,0),grammar)
        self.assertTrue(R.same(child.scope.program(1).run(),a<=b))
        self.assertEqual([s.operation for s in child.scope.graph.steps],['unname','conjunct'])
        q=a+0==a;g=gr((q,),equations=(q,));st=Y.initial(ctx((),a),g)
        child=Y.apply_action(st,('equation',0),g)
        self.assertTrue(R.same(child.scope.program(0).run(),q))

    def test_ordinary_actions_and_requirements_of_reached_state(self):
        a,b,k=map(T.var,'abk');scale=train()[0][0];target=k*a<=k*b
        context=ctx((a<=b,T.named('guard',0<=k+0)),k);grammar=gr((target,),lemmas=(scale,))
        root=Y.initial(context,grammar);path=(('unname',1,0),);child=Y.replay_path(context,path,grammar)
        for p,expected in [((),1),(path,0)]:
            q=C.minimum_missing_query(context,grammar,p,target)
            self.assertEqual(T.fast(q)({}),expected);self.assertEqual(T.evaluate(q,{}),expected)
            r=C.route_query(context,grammar,p,target)
            self.assertEqual(T.fast(r)({}),T.evaluate(r,{}))
        q=C.action_query(context,grammar,path);rows=T.fast(q)({})
        self.assertEqual(rows,T.evaluate(q,{}));self.assertIn(O.key(target),{r[3] for r in rows})
        route=child.scope.index().requirements(target)[0]
        for p in route['premises']:
            self.assertEqual(p['status'],'established')
            self.assertTrue(R.same(O.Program.from_data(p['program']).run(),R.decode(p['premise'])))

    def test_state_resource_limit_not_falsehood(self):
        a,b,c=map(T.var,'abc')
        with self.assertRaises(S.SearchIncomplete):C.Scope(ctx((a<=b,b<=c)),limits=G.Limits(nodes=1))
        goal=Y.Goal(ctx((a<=b,b<=c)),'fact',a<=c)
        with patch.object(C.Scope,'catalog',side_effect=S.SearchIncomplete('forced limit')):
            self.assertEqual(Y.synthesize(goal,{},gr(),max_depth=1).status,'budget_exhausted')
        # Unproved target terms must never be installed as assumptions.
        scope=C.Scope(ctx((),a,b),requests=(a<=b,))
        self.assertEqual(scope.snapshot()['obligations'][0]['status'],'open')
        self.assertEqual(scope.catalog(),())

    def test_same_visible_sets_different_proof_histories_not_quotiented(self):
        a,b=map(T.var,'ab');c=ctx((T.named('one',a<=b),T.named('two',a<=b)))
        g=gr((a<=b,));s=Y.initial(c,g)
        left=Y.apply_action(s,('unname',0,0),g);right=Y.apply_action(s,('unname',1,0),g)
        self.assertEqual(left.keys,right.keys)
        self.assertNotEqual(left.scope.snapshot()['rows'],right.scope.snapshot()['rows'])
        space=Y.program_space(C.canonical(c.to_data()),C.canonical(g.to_data()),1,100)
        paths=list(space);self.assertEqual(sum(1 for _,st in paths if O.key(a<=b) in st.keys),2)
        self.assertEqual(space.stats['duplicates'],0)
if __name__=='__main__':unittest.main()
