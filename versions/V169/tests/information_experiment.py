"""Reproduce exposed V123 training, transfer, applicability and proof evidence."""
from pathlib import Path
from fractions import Fraction
import itertools,json,os,time
from unittest.mock import patch
from psolve import information as I, egraph as G, equivalence as E, lemmas as L, terms as T, reasoning as R, obligations as O, synthesis as Y, termops as TO
from test_information import ctx,learn_structured,feedback
from psolve.evaluate import witness_term
from test_lemmas import train
from test_equivalence import train as eqtrain

def solve(goal,grammar,depth=8):
    start=time.perf_counter();r=Y.synthesize(goal,{},grammar,max_depth=depth)
    if r.program:
        if goal.kind=='fact':assert R.same(r.program.run(),goal.target)
        else:assert r.certificate.verify(goal.context,{})
    return dict(seconds=time.perf_counter()-start,depth=depth,actions=None if r.path is None else len(r.path),kernel_steps=None if r.program is None else len(r.program.steps),result=r.to_data())

def inspect(context,target,ls,rs=()):
    i=I.InformationIndex(context,ls,rs,(target,));actions=i.actions(all_alternatives=True)
    q=I.action_query(context,ls,rs,(target,));m=I.minimum_query(context,target,ls,rs)
    rows=tuple(a.row(j) for j,a in enumerate(actions))
    assert T.fast(q)({})==frozenset(rows)
    minimum=T.fast(m)({});x=T.var('_candidate')
    w=T.exists(x,I.action_domain(context,ls,rs,(target,)),(x[3]==O.key(target)) & (x[4]==minimum))
    answer=witness_term(w,{});assert answer['value']
    return dict(stats=i.stats(),snapshot=i.snapshot(),query=R.encode(q),rows=R.encode(rows),minimum_query=R.encode(m),minimum=minimum,
                minimum_witness_query=R.encode(w),minimum_witness=R.encode(answer['witness']),
                actions=[dict(kind=a.kind,rule=a.rule,program=a.program.to_data(),operands=list(a.operands)) for a in actions])

def main():
    path=Path('runs/v123_development')
    prior=L.Library.from_data(json.load(open(path/'v120_promoted_lemmas.json'))).lemmas
    rs=E.Library.from_data(json.load(open(path/'promoted_shared_rewrites.json'))).schemes
    ls=train()[0];_,trans=ls;scale=ls[0]
    structured,report,learner=learn_structured()
    new,learned,observations=feedback()
    full=L.Library(tuple({l.name:l for l in (*prior,*structured,*new)}.values()))
    (path/'promoted_information_lemmas.json').write_text(json.dumps(full.to_data(),indent=2)+'\n')
    a,b,c,d,e,p,k,h=map(T.var,'abcdepkh')
    # Freeze distinct transfer shapes here, never feed them into the learner.
    A,B,C,P=map(T.param,'ABCP')
    controls=[
        ('rational_offset_bridge',(A+Fraction(1,3)<=B+0,B<=C-2),A+Fraction(1,3)<=C-2,(trans,)),
        ('noncanonical_compound_premise',(P<=C,0<=B*B,P==A+Fraction(1,3)+B*B),A+Fraction(1,3)<=C,structured),
        ('learned_feedback_transfer',(A<=B+0,B<=C),A<=C,new)]
    transfer=[]
    for label,ps,q,library in controls:
        context=ctx(ps);g=Y.Goal(context,'fact',q);r=solve(g,Y.Grammar(lemmas=library,rewrites=rs,information=True),1)
        assert r['result']['status']=='proved_fact'
        prog=O.Program.from_data(r['result']['program']);conclusion=prog.run();n=0
        names=tuple(sorted(n for _,n in context.numeric_symbols))
        # Include thirds so the equality-defined rational offset has witnesses.
        grid=(Fraction(-1),Fraction(0),Fraction(1,3),Fraction(1),Fraction(4,3),Fraction(2),Fraction(3))
        for vals in itertools.product(grid,repeat=len(names)):
            env=dict(zip(names,vals))
            if all(T.fast(t)(env) for t in ps):assert T.fast(conclusion)(env);n+=1
        assert n>0
        transfer.append(dict(label=label,consistent_assignments=n,solve=r))
    comparisons=[]
    for label,ps,q,library,rewrites in [
        ('transitive_classes',(a<=b,c<=d,b==c),a<=d,(trans,),()),
        ('nonrepresentative_premise',(p<=c,0<=b,p==a+b),a<=c,structured,()),
        ('requested_syntax',(a<=b,c<=d,b==c),a<=d+0,(trans,),rs),
        ('duplicate_classes',(a<=b,a<=c,c<=d,b==c),a<=d,(trans,),()),
        ('alternative_costs',(a<=b,c<=d,b==c,a<=e,e==d),a<=d,(trans,),())]:
        context=ctx(ps);g=Y.Goal(context,'fact',q)
        rows=dict(label=label,structural=solve(g,Y.Grammar(lemmas=library,rewrites=rewrites),1),
                  v122=solve(g,Y.Grammar(lemmas=library,rewrites=rewrites,shared=True),1),
                  v123=solve(g,Y.Grammar(lemmas=library,rewrites=rewrites,information=True),1),
                  index=inspect(context,q,library,rewrites))
        assert rows['v123']['result']['status']=='proved_fact';comparisons.append(rows)
    noeq=solve(Y.Goal(ctx((a<=b,c<=d)),'fact',a<=d),Y.Grammar(lemmas=(trans,),information=True),2)
    no_type=solve(Y.Goal(O.FactContext((a<=b,c<=d,b==c)),'fact',a<=d),Y.Grammar(lemmas=(trans,),information=True),2)
    guard=[]
    target=k*a<=k*b
    g=Y.Grammar(lemmas=(scale,),rewrites=rs,information=True)
    for label,ps in [('absent',(a<=b,)),('wrong_sign',(a<=b,k<=0)),('equivalent',(a<=b,0<=h,k==h)),('named',(a<=b,T.named('guard',0<=k+0)))]:
        context=ctx(ps,k);i=I.InformationIndex(context,(scale,),rs,(target,));routes=i.requirements(target)
        q=I.requirement_query(context,target,(scale,),rs);m=I.minimum_missing_query(context,target,(scale,),rs)
        row=dict(label=label,routes=routes,query=R.encode(q),rows=R.encode(tuple(sorted(T.fast(q)({})))),minimum_query=R.encode(m),minimum_missing=T.fast(m)({}),
                 goal=solve(Y.Goal(context,'fact',target),g,1),snapshot=i.snapshot())
        if label=='named':
            missing=R.decode(routes[0]['premises'][1]['premise'])
            row['subgoal']=solve(Y.Goal(context,'fact',missing),g,2)
            row['after']=solve(Y.Goal(context,'fact',target),g,2)
        guard.append(row)
    # Ordinary integer-set narrowing, with automatic environment-configured grammar.
    bounds=[];s,x=T.var('S'),T.var('x')
    body=T.forall(x,s,x<=x*x+0+0)&T.forall(x,s,x*x<=7)
    for size in (2,3):
        domain=T.subsets(T.integers(1,None),size);context=O.UpperBoundObligation.create('S',domain,body);goal=Y.Goal(context)
        before=solve(goal,Y.Grammar(lemmas=prior,rewrites=rs))
        shared=solve(goal,Y.Grammar(lemmas=prior,rewrites=rs,shared=True))
        after=solve(goal,Y.Grammar(lemmas=prior,rewrites=rs,information=True))
        assert after['result']['certificate']['limit']==7
        with patch.dict(os.environ,{'PSOLVE_SYMBOLIC_LIBRARY':str((path/'v119_promoted_library.json').resolve()),'PSOLVE_LEMMA_LIBRARY':str((path/'promoted_information_lemmas.json').resolve()),'PSOLVE_REWRITE_LIBRARY':str((path/'promoted_shared_rewrites.json').resolve()),'PSOLVE_SHARED_INFORMATION':'1'}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction('S',domain,body);decision=red.decide({});evidence=list(TO.OBLIGATIONS)
        oracle=next((v for v in itertools.combinations(range(1,8),size) if T.fast(body)({'S':frozenset(v)})),None)
        assert decision==(oracle is not None);assert any(r.get('information_actions',0)>0 for r in evidence)
        bounds.append(dict(size=size,structural=before,v122=shared,v123=after,decision=decision,oracle=oracle,evidence=evidence))
    out=dict(structured_training=dict(report=report,observations=[p.to_data() for _,p in learner.examples.values()]),
             feedback=dict(report=learned,observations=[r.to_data() for r in observations]),catalog=full.to_data(),
             comparisons=comparisons,transfer=transfer,ablations=dict(no_equality=noeq,no_types=no_type),guards=guard,bounds=bounds)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
