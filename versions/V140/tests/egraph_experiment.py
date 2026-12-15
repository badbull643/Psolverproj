"""Exposed class matching, cost, shared proof, and solver bridge evidence."""
from pathlib import Path
from fractions import Fraction
from unittest.mock import patch
import json,itertools,time,os
from psolve import egraph as G,equivalence as E,lemmas as L,terms as T,reasoning as R,obligations as O,synthesis as Y,termops as TO
from test_egraph import learn_cost_rules,repeat,check_result
from test_equivalence import train,ctx,factctx

def solve(q,g,d=8):
    start=time.perf_counter();r=Y.synthesize(q,{},g,max_depth=d)
    if r.program:
        if q.kind=='fact':assert R.same(r.program.run(),q.target)
        else:assert r.certificate.verify(q.context,{})
    return dict(seconds=time.perf_counter()-start,depth=d,actions=None if r.path is None else len(r.path),kernel_steps=None if r.program is None else len(r.program.steps),result=r.to_data())

def graph_opt(seed,context,rules,**kw):
    start=time.perf_counter();r=G.optimize(seed,context,rules,**kw)
    if r['status']=='proved_representation':check_result(r)
    r['seconds']=time.perf_counter()-start;return r

def main():
    run=Path('runs/v122_development')
    prior=E.Library.from_data(json.load(open(run/'v121_promoted_rewrites.json'))).schemes
    ls=L.Library.from_data(json.load(open(run/'v120_promoted_lemmas.json'))).lemmas
    costrules,report,learner=learn_cost_rules()
    a,b,c,x,y,z=map(T.var,'abcxyz')
    feedback=E.Learner();generated=[]
    for p,q in ((a,b),(x+1,y*y)):
        r=graph_opt(p-q,factctx((p==q,)),costrules,mode='simplify')
        assert feedback.observe(O.Program.from_data(r['program']));generated.append(r)
    new,learned=feedback.learn();assert len(new)==1
    combined=E.Library(tuple({r.name:r for r in (*prior,*costrules,*new)}.values()))
    (run/'promoted_shared_rewrites.json').write_text(json.dumps(combined.to_data(),indent=2)+'\n')
    repeated=repeat(a+0,3)
    repetitions=dict(tree_cost=E.cost(repeated),v121=E.optimize(repeated,ctx(a),Y.Grammar(rewrites=prior),max_depth=3,max_states=64),
                     shared=graph_opt(repeated,ctx(a),prior,mode='simplify'))
    # Smaller instance both mechanisms complete at the same expression cost.
    small=repeat(a+0,1)
    repetitions['small_tree']=E.optimize(small,ctx(a),Y.Grammar(rewrites=prior),max_depth=3,max_states=512)
    repetitions['small_shared']=graph_opt(small,ctx(a),prior,mode='simplify')
    assert repetitions['small_tree']['cost']==repetitions['small_shared']['costs']['size']
    congruence=G.Graph(factctx((a==b,b==c)),(a*c,b*b)).saturate()
    proof=congruence.program(congruence.explain(*congruence.seed_ids))
    class_matching=dict(with_premise=graph_opt(a-b,factctx((a==b,)),costrules,mode='simplify'),
                        without_premise=graph_opt(a-b,ctx(a,b),costrules,mode='simplify'),
                        v121_structural=E.optimize(a-b,factctx((a==b,)),Y.Grammar(rewrites=costrules),max_depth=2),
                        chain=dict(program=proof.to_data(),graph=congruence.snapshot(),stats=congruence.stats()))
    cost_selection={obj:graph_opt(3*a,ctx(a),costrules,objective=obj) for obj in ('size','work','information')}
    cost_selection['available_symbol']=graph_opt(b,factctx((a==b,)),(),available=L.symbols((a,)),objective='information')
    cost_selection['eliminate_all']=graph_opt(a-b,factctx((a==b,)),costrules,mode='simplify',available=(),objective='information')
    # Different shape/fresh parameters with a proof and exact numeric differential.
    # The control expressions are frozen here and not added to learner observations.
    A,B,C,P,Q=map(T.param,('A','B','C','P','Q'))
    controls=[]
    cases=[('rational_offset',repeat(A+Fraction(1,3)+0,2),ctx(A),prior,'size',None),
           ('nonrepresentative_products',P+Q,factctx((P==A*B,Q==A*C)),prior,'size',L.symbols((A,B,C))),
           ('conditional_zero',(A+1)-(B*B),factctx((A+1==B*B,)),new,'size',None)]
    for label,t,context,rules,obj,avail in cases:
        result=graph_opt(t,context,rules,objective=obj,mode='simplify',available=avail);assert result['status']=='proved_representation'
        p=O.Program.from_data(result['program']);e=p.run()
        # Enumerate integer values satisfying the original assumptions. A finite
        # differential check is supplemental, not the certificate.
        names=sorted({n for _,n in context.numeric_symbols})
        checked=0
        for values in itertools.product(range(-2,3),repeat=len(names)):
            env=dict(zip(names,values))
            if all(T.fast(f)(env) for f in context.assumptions):
                assert T.fast(e)(env);checked+=1
        assert checked>0
        controls.append(dict(label=label,consistent_assignments=checked,result=result))
    # Ordinary integer-set proof: two zero wrappers, one shared action.
    s,x=T.var('S'),T.var('x');body=T.forall(x,s,x<=x*x+0+0)&T.forall(x,s,x*x<=7)
    bounds=[]
    for k in (2,3):
        d=T.subsets(T.integers(1,None),k);o=O.UpperBoundObligation.create('S',d,body);goal=Y.Goal(o)
        before=solve(goal,Y.Grammar(lemmas=ls,rewrites=prior))
        after=solve(goal,Y.Grammar(lemmas=ls,rewrites=prior,shared=True))
        assert after['result']['certificate']['limit']==7
        with patch.dict(os.environ,{'PSOLVE_SYMBOLIC_LIBRARY':str((run/'v119_promoted_library.json').resolve()),'PSOLVE_LEMMA_LIBRARY':str((run/'v120_promoted_lemmas.json').resolve()),'PSOLVE_REWRITE_LIBRARY':str((run/'promoted_shared_rewrites.json').resolve()),'PSOLVE_SHARED_REPRESENTATIONS':'1'}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction('S',d,body);decision=red.decide({});evidence=list(TO.OBLIGATIONS)
            assert evidence[0]['shared_actions']>=1 and evidence[0]['lemma_actions']>=1
        oracle=next((s for s in itertools.combinations(range(1,8),k) if T.fast(body)({'S':frozenset(s)})),None)
        assert decision==(oracle is not None)
        bounds.append(dict(size=k,before=before,after=after,decision=decision,oracle=oracle,evidence=evidence))
    limits=dict(node=graph_opt(a+0,ctx(a),prior,limits=G.Limits(nodes=2)),
                match=graph_opt(a+0,ctx(a),prior,limits=G.Limits(matches=1)))
    data=dict(cost_training=dict(report=report,observations=[dict(id=k,program=p.to_data()) for k,(_,p) in learner.examples.items()]),
              class_feedback=dict(report=learned,observations=generated),catalog=combined.to_data(),repeated=repetitions,
              class_matching=class_matching,cost_selection=cost_selection,transfer_controls=controls,bounds=bounds,limits=limits)
    print(json.dumps(data,indent=2))
if __name__=='__main__':main()
