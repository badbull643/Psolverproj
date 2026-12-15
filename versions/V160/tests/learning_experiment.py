"""Exposed training/transfer study; no problem-specific macro supplied."""
import json,time,itertools,sys
from pathlib import Path
from psolve import macros as M,synthesis as Y,obligations as O,reasoning as R,terms as T
from test_macros import training_fact,train_set,dependent_context

def main():
    run=Path('runs/v119_development')
    learner=M.Learner(); observations=[]
    for i in range(3):
        goal=training_fact(i); r=Y.synthesize(goal,{})
        assert r.program and R.same(r.program.run(),goal.target)
        observations.append(dict(family='general_fact',result=r.to_data(),mined=learner.observe(r.program)))
    for i in range(3):
        goal=Y.Goal(train_set(i));r=Y.synthesize(goal,{'n':4})
        assert r.certificate and r.certificate.verify()
        observations.append(dict(family='upper_bound',result=r.to_data(),mined=learner.observe(r.program)))
    macros,report=learner.promote(limit=4)
    assert macros
    library=M.MacroLibrary(macros)
    (run/'promoted_library.json').write_text(json.dumps(library.to_data(),indent=2)+'\n')
    grammar=Y.Grammar(macros=macros)
    # Transfer to different (dependent) quantifier domain and permuted assumptions.
    transfer=[]
    for order in itertools.permutations(range(4)):
        goal=dependent_context(order=order)
        r=Y.synthesize(goal,{},grammar,max_depth=1)
        assert r.program and R.same(r.program.run(),goal.target)
        transfer.append(dict(order=order,path=R.encode(r.path),expanded_steps=len(r.program.steps),status=r.status))
    # Weak static precondition admits a candidate whose dependent domain is wrong.
    m=next(m for m in macros if len(m.code)==2 and m.arity==3 and all(s[0]=='instantiate_one' for s in m.code))
    st=Y.initial(dependent_context(wrong=True).context)
    keys=tuple(O.key(t) for t in st.facts)
    approx=T.fast(m.applicability(exact=False))({'descriptors':st.descriptors,'fact_keys':keys})
    exact=M.choices(m,st.descriptors,keys)
    assert (0,1,2) in approx and (0,1,2) not in exact
    # Compare actual proof synthesis in new contexts (including timing, not a
    # controlled performance claim). Proof lengths refer to both models.
    s,a,b,c=map(T.var,('S','a','b','c')); n=T.param('n')
    d=T.subsets(T.integers(1,None),3)
    body=T.forall(a,s,T.member(n,s)) & T.forall(b,s,T.forall(c,s,c*c%b==0))
    o=O.UpperBoundObligation.create('S',d,body)
    comparisons=[]
    for goal,env in [(dependent_context(),{}),(Y.Goal(o),{'n':4})]:
        rows=[]
        for name,g in [('primitive',Y.Grammar()),('promoted',grammar)]:
            start=time.perf_counter();r=Y.synthesize(goal,env,g);elapsed=time.perf_counter()-start
            assert r.program and (r.certificate.verify() if r.certificate else R.same(r.program.run(),goal.target))
            rows.append(dict(route=name,seconds=elapsed,actions=len(r.path),expanded_steps=len(r.program.steps),result=r.to_data()))
        comparisons.append(rows)
    data=dict(training=observations,promotion=report,transfers=transfer,
              weak_contract_counterexample=dict(input_indices=[0,1,2],static_count=len(approx),exact_count=len(exact),
                input_facts=[R.encode(st.facts[i]) for i in (0,1,2)]),
              comparisons=comparisons)
    print(json.dumps(data,indent=2))

if __name__=='__main__':main()
