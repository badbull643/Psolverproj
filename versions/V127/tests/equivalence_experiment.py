"""Exposed learned representation, cost, feedback and old-solver integration."""
from pathlib import Path
from fractions import Fraction
import json,itertools,time,os
from unittest.mock import patch
from psolve import equivalence as E,lemmas as L,terms as T,reasoning as R,obligations as O,synthesis as Y,macros as M,termops as TO
from test_equivalence import train,second_round,neutral_rules,ctx,factctx
from test_lemmas import train as inequalities

def record(q,g,d=8):
    start=time.perf_counter();result=Y.synthesize(q,{},g,max_depth=d)
    if result.program:
        if q.kind=='fact':assert R.same(result.program.run(),q.target)
        else:assert result.certificate.verify(q.context,{})
    return dict(seconds=time.perf_counter()-start,depth=d,actions=None if result.path is None else len(result.path),kernel_steps=None if result.program is None else len(result.program.steps),result=result.to_data())

def main():
    run=Path('runs/v121_development');run.mkdir(parents=True,exist_ok=True)
    rs,first,learner=train();secondrs,second,generated=second_round(rs)
    neutral,neutralreport=neutral_rules()
    a,b,c,x,y,z=map(T.var,'abcxyz')
    neutral_observations=[E.prove((),q).to_data() for q in (a+b==b+a,(x*y)+(x-1)==(x-1)+(x*y),a+(-a)==0,(x*y)+(-(x*y))==0)]
    conditional=E.Learner()
    for ps,q in [((a==b,),a*c==b*c),((x+1==y*y,),(x+1)*(z-2)==y*y*(z-2))]:
        conditional.observe(E.prove(ps,q))
    conditionalrs,conditionalreport=conditional.learn()
    lib=E.Library(tuple({r.name:r for r in (*rs,*secondrs,*neutral,*conditionalrs)}.values()))
    (run/'promoted_rewrites.json').write_text(json.dumps(lib.to_data(),indent=2)+'\n')
    A,B,C=map(T.param,('A','B','C'));p=A+Fraction(1,3);q=B*B
    expr=p*q+p*0;cxt=ctx(A,B)
    comparisons={
        'first_round_depth_2':E.optimize(expr,cxt,Y.Grammar(rewrites=rs),max_depth=2),
        'first_round_depth_3':E.optimize(expr,cxt,Y.Grammar(rewrites=rs),max_depth=3),
        'second_round_depth_2':E.optimize(expr,cxt,Y.Grammar(rewrites=secondrs),max_depth=2),
    }
    assert comparisons['first_round_depth_3']['cost']==comparisons['second_round_depth_2']['cost']<comparisons['first_round_depth_2']['cost']
    neutral_case=(-A)+A
    neutral_comparison={
        'simplify':E.optimize(neutral_case,ctx(A),Y.Grammar(rewrites=neutral),max_depth=3),
        'explore':E.optimize(neutral_case,ctx(A),Y.Grammar(rewrites=neutral,rewrite_mode='explore'),max_depth=3),
        'budget':E.optimize(neutral_case,ctx(A),Y.Grammar(rewrites=neutral,rewrite_mode='explore'),max_depth=3,max_states=1),
    }
    assert neutral_comparison['explore']['cost']==1 and neutral_comparison['budget']['status']=='budget_exhausted'
    d=T.integers(-10,10)
    ps=(a<=b,b<=c,T.named('type',T.member(a,d)),T.member(b,d),T.member(c,d))
    ls,_,_=inequalities()
    types=record(Y.Goal(O.FactContext(ps),'fact',a<=c),Y.Grammar(lemmas=ls),2)
    assert types['result']['status']=='proved_fact'
    conditional_case=record(Y.Goal(factctx((a==b,a*c<=z)),'fact',b*c<=z),Y.Grammar(rewrites=conditionalrs,rewrite_mode='explore'),1)
    # Structural mismatch blocks the old learner's otherwise valid transitivity.
    s,x=T.var('S'),T.var('x');body=T.forall(x,s,x<=x*x+0)&T.forall(x,s,x*x<=7)
    bounds=[]
    for size in (2,3):
        domain=T.subsets(T.integers(1,None),size);o=O.UpperBoundObligation.create('S',domain,body)
        before=record(Y.Goal(o),Y.Grammar(lemmas=ls))
        after=record(Y.Goal(o),Y.Grammar(lemmas=ls,rewrites=rs))
        assert before['result']['status']=='no_program_within_depth' and after['result']['certificate']['limit']==7
        g=Y.Grammar(lemmas=ls,rewrites=rs)
        requirements=Y.requirements(Y.synthesize(Y.Goal(o),{},g),{},g)
        with patch.dict(os.environ,{'PSOLVE_LEMMA_LIBRARY':str((run/'v120_promoted_lemmas.json').resolve()),'PSOLVE_REWRITE_LIBRARY':str((run/'promoted_rewrites.json').resolve()),'PSOLVE_SYMBOLIC_LIBRARY':str((run/'v119_promoted_library.json').resolve())}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            reducer=TO.SetReduction('S',domain,body);decision=reducer.decide({});evidence=list(TO.OBLIGATIONS)
            assert evidence[0]['rewrite_actions']>=1 and evidence[0]['lemma_actions']>=1
        witness=next((s for s in itertools.combinations(range(1,8),size) if T.fast(body)({'S':frozenset(s)})),None)
        assert decision==(witness is not None)
        bounds.append(dict(size=size,before=before,after=after,requirements=requirements,decision=decision,finite_oracle_witness=witness,evidence=evidence))
    out=dict(first_round=dict(report=first,observations=[dict(id=k,program=p.to_data()) for k,(_,p) in learner.examples.items()]),
             second_round=dict(report=second,observations=generated),neutral_round=dict(report=neutralreport,observations=neutral_observations),
             conditional_round=dict(report=conditionalreport,observations=[dict(id=k,program=p.to_data()) for k,(_,p) in conditional.examples.items()]),
             catalog=lib.to_data(),representation_comparison=comparisons,neutral_comparison=neutral_comparison,typed_lemma=types,
             conditional_rewrite=conditional_case,bound_integration=bounds)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
