"""Exposed two-round learning experiment, portable evidence and ablations."""
from pathlib import Path
from fractions import Fraction
import itertools,json,time,os
from unittest.mock import patch
from psolve import lemmas as L, synthesis as Y, terms as T, reasoning as R, obligations as O, macros as M
from test_lemmas import train,goal,second_round

def record(q,grammar,depth):
    start=time.perf_counter()
    r=Y.synthesize(q,{},grammar,max_depth=depth)
    elapsed=time.perf_counter()-start
    if r.program:
        transported=O.Program.from_data(json.loads(json.dumps(r.program.to_data())))
        if q.kind=='fact': assert R.same(transported.run(),q.target)
        else:
            assert r.certificate and O.BoundCertificate.from_data(r.certificate.to_data()).verify(q.context,{})
            transported.run()
    return dict(depth=depth,seconds=elapsed,actions=None if r.path is None else len(r.path),
                kernel_steps=None if r.program is None else len(r.program.steps),result=r.to_data())

def main():
    run=Path('runs/v120_development'); run.mkdir(parents=True,exist_ok=True)
    ls,first,learner=train(); secondls,second,generated=second_round(ls)
    a,b,x,y,k=map(T.var,'abxyk')
    strict=L.Learner()
    for ps,out in [((a<b,),2*a<2*b),((x+1<y,),3*(x+1)<3*y)]:
        assert strict.observe(L.prove(ps,out))
    strictls,strict_report=strict.learn()
    active=L.Library(ls+secondls+strictls)
    (run/'promoted_lemmas.json').write_text(json.dumps(active.to_data(),indent=2)+'\n')
    # Novel expressions, fresh symbol names, and rational offsets.
    A,B,C,K=map(T.param,('A','B','C','K'))
    A=A+Fraction(1,3); B=B*B; C=C-2; K=K+Fraction(1,2)
    q=goal((K>=0,A<=B,B<=C),K*A<=K*C)
    variants={
        'old_logical_grammar':record(q,Y.Grammar(),3),
        'first_round_depth_1':record(q,Y.Grammar(lemmas=ls),1),
        'first_round_depth_2':record(q,Y.Grammar(lemmas=ls),2),
        'second_round_depth_1':record(q,Y.Grammar(lemmas=secondls),1),
    }
    assert variants['first_round_depth_2']['actions']==2 and variants['second_round_depth_1']['actions']==1
    transfers=[]
    for order in itertools.permutations(q.context.assumptions):
        row=record(goal(order,q.target),Y.Grammar(lemmas=secondls),1)
        assert row['actions']==1
        transfers.append(row)
    # Guard ablation, strictness, and explicit rational-sort hypotheses.
    scale_goal=goal((0<=K,A<=C),K*A<=K*C)
    bad_target=K*A<K*C
    controls={
        'with_guard':record(scale_goal,Y.Grammar(lemmas=ls),1),
        'without_guard':record(goal((A<=C,),scale_goal.target),Y.Grammar(lemmas=ls),1),
        'wrong_sign':record(goal((K<=0,A<=C),scale_goal.target),Y.Grammar(lemmas=ls),1),
        'untyped_symbols':record(Y.Goal(O.FactContext(scale_goal.context.assumptions),'fact',scale_goal.target),Y.Grammar(lemmas=ls),1),
        'strict_with_strict_guard':record(goal((A<C,0<K),bad_target),Y.Grammar(lemmas=strictls),1),
        'strict_with_weak_guard':record(goal((A<C,0<=K),bad_target),Y.Grammar(lemmas=strictls),1),
    }
    # Actual V119 learned macro catalog, not a manually authored macro.
    from test_macros import train_double
    macros,_=train_double();u,v,x,y,k=map(T.var,'uvxyk');dom=T.wrap(frozenset((1,2,3)))
    ps=(T.forall(u,dom,T.forall(v,dom,u<=v+10)),T.member(x,dom),T.member(y,dom),0<=k)
    mixed=Y.Goal(O.FactContext(ps,L.symbols((x,y,k))),'fact',k*x<=k*(y+10))
    mixed_rows={
        'logical_and_lemmas_depth_2':record(mixed,Y.Grammar(lemmas=ls),2),
        'logical_and_lemmas_depth_3':record(mixed,Y.Grammar(lemmas=ls),3),
        'macros_and_lemmas_depth_2':record(mixed,Y.Grammar(macros=macros,lemmas=ls),2),
    }
    # Bridge back into the existing integer-set and exact affine-bound checker.
    from psolve import termops as TO
    s,x=T.var('S'),T.var('x')
    body=T.forall(x,s,x<=x*x)&T.forall(x,s,x*x<=7)
    bounds=[]
    for size in (2,3):
        domain=T.subsets(T.integers(1,None),size)
        o=O.UpperBoundObligation.create('S',domain,body); q=Y.Goal(o)
        before=record(q,Y.Grammar(),8); after=record(q,Y.Grammar(lemmas=ls),8)
        assert before['result']['status']=='no_program_within_depth'
        cert=O.BoundCertificate.from_data(after['result']['certificate'])
        assert cert.limit==7 and cert.verify(o,{})
        g=Y.Grammar(lemmas=ls)
        result=Y.synthesize(q,{},g)
        requirements=Y.requirements(result,{},g)
        with patch.dict(os.environ,{'PSOLVE_LEMMA_LIBRARY':str((run/'promoted_lemmas.json').resolve())}):
            TO.OBLIGATIONS.clear(); TO.DERIVED.clear(); TO._SEEN.clear()
            reducer=TO.SetReduction('S',domain,body)
            decision=reducer.decide({})
            evidence=list(TO.OBLIGATIONS)
            assert evidence[0]['lemma_actions']>=1
        witness=next((s for s in itertools.combinations(range(1,8),size) if T.fast(body)({'S':frozenset(s)})),None)
        assert decision==(witness is not None)
        bounds.append(dict(size=size,before=before,after=after,requirements=requirements,decision=decision,
                           finite_oracle_witness=witness,ordinary_solver_evidence=evidence))
    out=dict(first_round=dict(report=first,observations=[dict(id=k,program=p.to_data()) for k,(_,p) in learner.examples.items()]),
             second_round=dict(report=second,observations=[r.to_data() for r in generated]),
             strict_round=dict(report=strict_report,observations=[dict(id=k,program=p.to_data()) for k,(_,p) in strict.examples.items()]),
             catalog=active.to_data(),necessity={l.name:L.audit_premises(l) for l in active.lemmas},
             transfer=variants,permutations=transfers,controls=controls,mixed=mixed_rows,bound_integration=bounds)
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
