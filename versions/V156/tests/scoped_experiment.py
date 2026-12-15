"""Frozen V124 development suite and controlled incremental-state experiments."""
from pathlib import Path
import hashlib,itertools,json,os,time
from unittest.mock import patch
from psolve import scoped as C,information as I,egraph as G,terms as T,reasoning as R,obligations as O,synthesis as Y,lemmas as L,equivalence as E,termops as TO
from test_information import ctx

def solve(goal,grammar,depth):
    start=time.perf_counter();r=Y.synthesize(goal,{},grammar,max_depth=depth)
    if r.program:
        if goal.kind=='fact':assert R.same(r.program.run(),goal.target)
        else:assert r.certificate.verify(goal.context,{})
    return dict(seconds=time.perf_counter()-start,result=r.to_data(),actions=None if r.path is None else len(r.path),kernel_steps=None if r.program is None else len(r.program.steps))

def query(q):
    v=T.fast(q)({});assert T.evaluate(q,{})==v
    return dict(query=R.encode(q),value=R.encode(v))

def fixed_path(context,grammar,targets):
    I.catalog.cache_clear();g_init=G.Graph.__init__;g_sat=G.Graph.saturate
    counts=dict(graph_constructions=0,saturation_runs=0,saturation_match_checks=0)
    def init(self,*a,**kw):counts['graph_constructions']+=1;return g_init(self,*a,**kw)
    def sat(self):
        counts['saturation_runs']+=1;old=self.match_checks
        out=g_sat(self);counts['saturation_match_checks']+=self.match_checks-old;return out
    snapshots=[];path=[];start=time.perf_counter()
    with patch.object(G.Graph,'__init__',init),patch.object(G.Graph,'saturate',sat):
        state=Y.initial(context,grammar)
        for target in targets:
            offered=list(Y.operands(state,grammar))
            if state.scope is not None:snapshots.append(dict(path=R.encode(tuple(path)),snapshot=state.scope.snapshot(),metrics=state.scope.metrics()))
            for a in offered:
                # Follow the same exact fact sequence without enumerating
                # unselected children. Ordinary catalogue order decides ties.
                if a[0]=='information':
                    rows=state.scope.catalog() if grammar.incremental else I.catalog(Y.information_data(state,grammar))
                    if rows[a[1]][0][3]!=O.key(target):continue
                elif a[0]=='unname' and not R.same(state.facts[a[1]].args[1],target):continue
                else:
                    if a[0]!='unname':continue
                child=Y.apply_action(state,a,grammar)
                if child is not None and R.same(child.facts[-1],target):state=child;path.append(a);break
            else:raise AssertionError('fixed target not constructible: '+T.show(target))
        if state.scope is not None:snapshots.append(dict(path=R.encode(tuple(path)),snapshot=state.scope.snapshot(),metrics=state.scope.metrics()))
    seconds=time.perf_counter()-start
    p=Y._program(context,state,len(state.facts)-1);assert R.same(p.run(),targets[-1])
    return dict(counts=counts,seconds=seconds,path=R.encode(tuple(path)),grammar=grammar.to_data(),program=p.to_data(),snapshots=snapshots)

def main():
    run=Path('runs/v124_development');fixture=Path('tests/fixtures/v124_scoped_evaluation.json')
    sha=hashlib.sha256(fixture.read_bytes()).hexdigest()
    assert sha==(run/'evaluation_freeze.txt').read_text().split()[0]
    ls=L.Library.from_data(json.load(open(run/'promoted_information_lemmas.json'))).lemmas
    rs=E.Library.from_data(json.load(open(run/'promoted_shared_rewrites.json'))).schemes
    old=Y.Grammar(lemmas=ls,rewrites=rs,information=True);new=Y.Grammar(lemmas=ls,rewrites=rs,information=True,incremental=True)
    fixed=[]
    for case in json.load(open(fixture))['cases']:
        goal=Y.Goal.from_data(case['goal']);a=solve(goal,old,case['depth']);b=solve(goal,new,case['depth'])
        assert a['result']['status']==b['result']['status']==case['expected']
        row=dict(case=case,v123=a,v124=b)
        if b['result']['program']:
            actual=Y.goal_grammar(goal,new);st=Y.replay_path(goal.context,R.decode(b['result']['path']),actual)
            row['snapshot']=st.scope.snapshot()
        fixed.append(row)
    a,b,c,d,e,k=map(T.var,'abcdek');target=a<=e
    context=ctx((a+0<=b,c<=d,T.named('irrelevant',T.wrap(True)),T.named('link',b==c),T.named('guard',0<=k),T.named('extra',d<=e)),target)
    targets=(T.wrap(True),b==c,0<=k,d<=e,a<=d,target)
    from dataclasses import replace
    before=fixed_path(context,replace(old,requests=(target,)),targets)
    after=fixed_path(context,replace(new,requests=(target,)),targets)
    for row in after['snapshots']:
        s=row['snapshot'];C.verify_snapshot(s);row['facts_query']=query(C.fact_query(s));row['open_query']=query(C.open_query(s))
    reuse=dict(context=context.to_data(),targets=R.encode(targets),v123=before,v124=after)
    # Distinct sibling branches and alternate dependencies for the same fact.
    a,b,c,d,x,y=map(T.var,'abcdxy');g=replace(new,requests=(a<=d,))
    c0=ctx((a<=b,c<=d,T.named('link',b==c),T.named('unrelated',x==y)))
    root=Y.initial(c0,g);left=Y.apply_action(root,('unname',2,0),g);right=Y.apply_action(root,('unname',3,0),g)
    for v in (root,left,right):v.scope.catalog()
    branch=dict(context=c0.to_data(),grammar=g.to_data(),root=root.scope.snapshot(),left=left.scope.snapshot(),right=right.scope.snapshot(),
                left_query=query(C.action_query(c0,g,(('unname',2,0),))),right_query=query(C.action_query(c0,g,(('unname',3,0),))))
    assert any(r[3]==O.key(a<=d) for r in R.decode(branch['left_query']['value']))
    assert not any(r[3]==O.key(a<=d) for r in R.decode(branch['right_query']['value']))
    c0=ctx((T.named('first',a<=b),T.named('second',a<=b)))
    g=replace(new,requests=(a<=b,));root=Y.initial(c0,g);l=Y.apply_action(root,('unname',0,0),g);r=Y.apply_action(root,('unname',1,0),g)
    assert l.keys==r.keys and l.scope.snapshot()['rows']!=r.scope.snapshot()['rows']
    histories=dict(left=l.scope.snapshot(),right=r.scope.snapshot())
    # Re-apply existing requirement machinery to an actual reached scope.
    target=k*a<=k*b;scale=next(l for l in ls if len(l.premises)==2 and R.same(l.premises[1],0<=T.Node('hole',2)) and l.conclusion.args[0].op=='mul')
    g=replace(new,lemmas=(scale,),requests=(target,));c0=ctx((a<=b,T.named('guard',0<=k+0)),k)
    routes=[]
    for path in ((),(('unname',1,0),)):
        st=Y.replay_path(c0,path,g);index=st.scope.index()
        rows=index.requirements(target);routes.append(dict(path=R.encode(path),snapshot=st.scope.snapshot(),routes=rows,
            route_query=query(C.route_query(c0,g,path,target)),minimum_missing=query(C.minimum_missing_query(c0,g,path,target)),
            action_query=query(C.action_query(c0,g,path))))
    # Ordinary set-reduction with unchanged time budget; disclose if cold
    # timing leaves an attempt unresolved rather than claiming success.
    bounds=[];s,x=T.var('S'),T.var('x');body=T.forall(x,s,x<=x*x+0+0)&T.forall(x,s,x*x<=7)
    for size in (2,3):
        dom=T.subsets(T.integers(1,None),size);o=O.UpperBoundObligation.create('S',dom,body)
        r=solve(Y.Goal(o),new,6);assert r['result']['certificate']['limit']==7
        with patch.dict(os.environ,{'PSOLVE_SYMBOLIC_LIBRARY':str((run/'v119_promoted_library.json').resolve()),'PSOLVE_LEMMA_LIBRARY':str((run/'promoted_information_lemmas.json').resolve()),'PSOLVE_REWRITE_LIBRARY':str((run/'promoted_shared_rewrites.json').resolve()),'PSOLVE_INCREMENTAL_INFORMATION':'1'}):
            TO.OBLIGATIONS.clear();TO.DERIVED.clear();TO._SEEN.clear()
            red=TO.SetReduction('S',dom,body);decision=red.decide({});evidence=list(TO.OBLIGATIONS)
        oracle=next((v for v in itertools.combinations(range(1,8),size) if T.fast(body)({'S':frozenset(v)})),None)
        assert decision is None or decision==(oracle is not None)
        bounds.append(dict(size=size,solve=r,decision=decision,oracle=oracle,evidence=evidence))
    print(json.dumps(dict(fixture_sha256=sha,fixture=fixed,carry_forward=reuse,branch=branch,distinct_histories=histories,routes=routes,bounds=bounds),indent=2))
if __name__=='__main__':main()
