"""V125 exact DAG recombination, assumption projection and portable optimization."""
import copy,json,unittest
from unittest.mock import patch
from psolve import proofopt as P,scoped as C,terms as T,reasoning as R,obligations as O,synthesis as Y,lemmas as L,spaces as S,egraph as G,equivalence as E
from psolve.evaluate import witness_term
from test_information import ctx
from test_lemmas import train

def named_n(t,n,label):
    for i in range(n):t=T.named(label+str(i),t)
    return t

def gr(requests=(),lemmas=()):
    return Y.Grammar(lemmas=lemmas,information=True,incremental=True,optimize_proofs=True,requests=requests)

def unname_chain(state,grammar,index,n):
    path=[]
    for _ in range(n):
        a=('unname',index,0);n0=len(state.facts)
        child=Y.apply_action(state,a,grammar);assert child is not None
        path.append(a);state=child;index=n0 if len(state.facts)>n0 else next(i for i,t in enumerate(state.facts) if R.same(t,state.scope.graph.facts[-1]))
    return state,tuple(path),index

def joint_state():
    a,b,c,d=map(T.var,'abcd');targets=(a<=b,c<=d);context=ctx((named_n(targets[0],3,'A'),named_n(targets[1],3,'B'),named_n(targets[0]&targets[1],3,'shared')))
    grammar=gr(targets);state=Y.initial(context,grammar);path=[]
    for i in range(3):
        state,p,index=unname_chain(state,grammar,i,3);path.extend(p)
    for j in (0,1):
        a=('conjunct',index,j);state=Y.apply_action(state,a,grammar);assert state is not None;path.append(a)
    return context,grammar,state,tuple(path),targets

def tradeoff():
    a,b,c=map(T.var,'abc');target=a<=c
    context=ctx((a<=b,b<=c,named_n(target,2,'independent'),T.wrap(True)))
    grammar=gr((target,),train()[0])
    result=P.collect(context,grammar,(target,),2,64)
    assert result['status']=='complete_within_path_bounds'
    return context,grammar,target,result

class ProofOpt(unittest.TestCase):
    def test_tradeoff_and_projected_assumptions(self):
        c,g,t,r=tradeoff();data=r['archive']
        step=P.optimize(data,(t,),'steps');info=P.optimize(data,(t,),'information');work=P.optimize(data,(t,),'work')
        self.assertEqual(step['score'],1);self.assertEqual(step['bundle']['dependencies'],[0,1])
        self.assertEqual(info['score'],1);self.assertEqual(info['bundle']['dependencies'],[2])
        self.assertEqual(info['bundle']['costs']['steps'],2);self.assertEqual(work['score'],2)
        for result in (step,info,work):
            bundle=result['bundle'];self.assertTrue(R.same(P.verify_bundle(bundle)[0],t))
            keep,p=P.project_context(bundle);self.assertEqual(tuple(bundle['dependencies']),keep)
            self.assertTrue(R.same(p.run(),t));self.assertEqual(p.obligation.numeric_symbols,c.numeric_symbols)
        self.assertEqual(P.optimize(data,(t,),'information',available=(0,1))['score'],2)
        self.assertEqual(P.optimize(data,(t,),'steps',available=(2,))['score'],2)
        self.assertEqual(P.optimize(data,(t,),'steps',available=(0,))['status'],'no_proof_in_archive')

    def test_shared_joint_DAG_beats_individual_step_minima(self):
        context,grammar,state,path,targets=joint_state();data=P.from_snapshot(state.scope.snapshot())
        individual=[P.optimize(data,(t,),'steps') for t in targets]
        joint=P.optimize(data,targets,'steps')
        self.assertEqual([r['score'] for r in individual],[3,3])
        self.assertEqual(joint['score'],5);self.assertEqual(joint['bundle']['dependencies'],[2])
        self.assertEqual(len(joint['bundle']['steps']),5)
        self.assertEqual([len(p.steps) for p in P.programs(joint['bundle'])],[4,4])
        self.assertTrue(all(R.same(a,b) for a,b in zip(P.verify_bundle(joint['bundle']),targets)))
        self.assertEqual(state.scope.metrics()['alternative_proofs_retained'],2)
        self.assertEqual(state.scope.refs,Y.replay_path(context,path,grammar).scope.refs)

    def test_recombine_late_cheaper_premise_with_recorded_consequence(self):
        a,b,c=map(T.var,'abc');target=a<=c;prem=a<=b
        context=ctx((named_n(prem,2,'long'),T.named('short',prem),b<=c))
        g=gr((target,),train()[0]);root=Y.initial(context,g)
        s,p,_=unname_chain(root,g,0,2)
        act=next(('information',r[0][0]) for r in s.scope.catalog() if r[0][3]==O.key(target))
        s=Y.apply_action(s,act,g);self.assertTrue(R.same(s.facts[-1],target))
        before=s.scope.program(len(s.facts)-1);self.assertEqual(len(before.steps),3)
        ch=Y.apply_action(s,('unname',1,0),g)
        self.assertEqual(s.keys,ch.keys);self.assertEqual(len(s.facts),len(ch.facts))
        self.assertEqual(len(ch.scope.program(len(s.facts)-1).steps),3)
        result=P.optimize(P.from_snapshot(ch.scope.snapshot()),(target,),'steps')
        self.assertEqual(result['score'],2);self.assertEqual(result['bundle']['dependencies'],[1,2])
        self.assertEqual(len(Y._program(context,ch,len(ch.facts)-1).steps),2)
        self.assertIsNone(Y.apply_action(ch,('unname',1,0),g))

    def test_automatic_alternatives_only_for_selected_conclusion(self):
        a,b,c,d,e=map(T.var,'abcde');target=a<=d
        context=ctx((a<=b,b<=d,a<=c,c<=d,d<=e))
        g=gr((target,),train()[0]);s=Y.initial(context,g)
        rows=[r for r,_ in s.scope.catalog() if r[3]==O.key(target)]
        self.assertGreaterEqual(len(rows),2)
        ch=Y.apply_action(s,('information',rows[0][0]),g)
        self.assertEqual(len(ch.facts),len(s.facts)+1)
        self.assertNotIn(O.key(b<=e),ch.keys)
        self.assertGreaterEqual(ch.scope.metrics()['alternative_proofs_retained'],1)
        data=P.from_snapshot(ch.scope.snapshot())
        for support in ((0,1),(2,3)):
            self.assertEqual(P.optimize(data,(target,),'steps',available=support)['bundle']['dependencies'],list(support))
        self.assertFalse(any(R.same(t,target) for t in s.scope.graph.facts))

    def test_exact_operational_key_not_fact_set_quotient(self):
        a,b=map(T.var,'ab');q=a<=b;context=ctx((T.named('one',q),T.named('two',q)));g=gr((q,))
        s=Y.initial(context,g);l=Y.apply_action(s,('unname',0,0),g);r=Y.apply_action(s,('unname',1,0),g)
        self.assertEqual(l.keys,r.keys);self.assertNotEqual(l.scope.operational_key(),r.scope.operational_key())
        p=Y.replay_path(context,(('unname',0,0),),g);self.assertEqual(l.scope.operational_key(),p.scope.operational_key())
        self.assertEqual(Y.Grammar.from_data(g.to_data()).to_data(),g.to_data())
        self.assertFalse(g.without('incremental').optimize_proofs)

    def test_ordinary_minimum_and_witness_portable(self):
        _,_,t,r=tradeoff();report=P.optimize(r['archive'],(t,),'information')
        for q0 in [report['minimum_query'],report['witness_query']]:
            q=R.decode(json.loads(json.dumps(q0)));self.assertEqual(T.fast(q)({}),T.evaluate(q,{}))
        q=R.decode(report['witness_query']);self.assertEqual(witness_term(q,{})['witness'],R.decode(report['witness']))
        q=P.frontier_query(r['archive'],(t,));self.assertEqual(T.fast(q)({}),frozenset(R.decode(report['frontier'])))
        # Replaying the selected certificate requires neither graph matching nor optimization.
        with patch.object(P.Optimizer,'__init__',side_effect=AssertionError),patch.object(G.Graph,'saturate',side_effect=AssertionError):
            P.verify_bundle(report['bundle'])

    def test_budget_and_missing_candidate_not_math_false(self):
        _,_,t,r=tradeoff();data=r['archive']
        limited=P.optimize(data,(t,),limits=P.Limits(options_per_fact=1))
        self.assertEqual(limited['status'],'proved_best_recorded');self.assertTrue(limited['stats']['reasons'])
        self.assertTrue(R.same(P.verify_bundle(limited['bundle'])[0],t))
        partial=P.optimize_goal(O.context_from_data(data['context']),Y.Grammar.from_data(r['grammar']),(t,),max_depth=2,max_states=1)
        self.assertEqual(partial['collection']['status'],'partial');self.assertEqual(partial['result']['status'],'unresolved_budget')

    def test_bundle_and_archive_tampering_rejected(self):
        _,_,t,r=tradeoff();b=P.optimize(r['archive'],(t,),'information')['bundle']
        for bad in ('cost','deps','premise','result','weight'):
            forged=copy.deepcopy(b)
            if bad=='cost':forged['costs']['steps']+=1
            elif bad=='deps':forged['dependencies']=[]
            elif bad=='premise':forged['steps'][0]['premises']=[999]
            elif bad=='result':forged['results']=[0]
            else:forged['weights']['unname']=0
            with self.assertRaises((ValueError,IndexError)):P.verify_bundle(forged)
        broken=copy.deepcopy(r['archive']);broken['steps'][0]['premises']=[999]
        with self.assertRaises((ValueError,IndexError)):P.optimize(broken,(t,))

    def test_cycles_are_not_needed_for_proof(self):
        a,b=map(T.var,'ab');q=a<=b;context=ctx((q,T.named('direct',q)))
        g=gr((q,));s=Y.initial(context,g);child=Y.apply_action(s,('unname',1,0),g)
        # A second proof of an established root assumption can eliminate
        # dependence on that assumption when only the other root is available.
        data=P.from_snapshot(child.scope.snapshot())
        result=P.optimize(data,(q,),'steps',available=(1,))
        self.assertEqual(result['score'],1);self.assertEqual(result['bundle']['dependencies'],[1])
        c,ss,facts=P.decode_archive(data)
        eq,st=E.make_equation(c.numeric_symbols,facts,a==a,())
        facts.append(eq)
        _,loop=E.make_rewrite(c.numeric_symbols,facts,0,(0,),eq,(len(facts)-1,),explicit=True)
        cyclic=P.archive(c,ss+(st,loop))
        result=P.optimize(cyclic,(q,),'steps',available=(1,))
        self.assertEqual(result['score'],1);self.assertTrue(result['stats']['complete_within_archive'])

    def test_first_witness_optimization_integration(self):
        c,g,t,_=tradeoff();r=Y.synthesize(Y.Goal(c,'fact',t),{},g,max_depth=2)
        self.assertEqual(r.status,'proved_fact');self.assertTrue(R.same(r.program.run(),t))
        self.assertEqual(len(r.program.steps),1)
        self.assertTrue(T.fast(R.decode(R.encode(r.query)))({}))

if __name__=='__main__':unittest.main()
