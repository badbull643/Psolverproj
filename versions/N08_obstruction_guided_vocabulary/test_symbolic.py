from test_refine import *

def main():
    rng=Random(1207);small=0;weighted=0;records=[]
    for case in range(60):
        n=3 if case<40 else 4;ms=features(n,2);base=ms[:1];pool=ms[1:];p=len(pool)
        rules=[]
        for _ in range(rng.randrange(1,5)):
            out=list(identity(n));i=rng.randrange(n);out[i]^=frozenset(rng.sample(range(1<<n),rng.randrange(1,4)))
            rules.append(Rule(tuple(out),rng.choice([ONE,frozenset({1<<rng.randrange(n)}),frozenset({0,1<<rng.randrange(n)})])))
        s,t=rng.sample(range(1<<n),2);values=[lift(ms,x) for x in range(1<<n)];edges=graph(n,rules)
        sym=SymbolicDirectionOracle(rules,s,t,base,pool);explicit=DirectionOracle(values,edges,s,t,1,p)
        for mask in (range(1<<p) if n==3 else [rng.randrange(1<<p) for _ in range(20)]):
            a=sym(mask);b=explicit(mask);assert a['ok']==b['ok'];small+=1
            if a['ok']:assert explicit.verify_predicate(mask,a['reachable_signatures'])
            else:
                assert a['cut']==explicit.path_cut(mask,[(x,y) for j,x,y in a['path']])
        weights=[rng.randrange(1,6) for _ in pool];a=optimise(sym,weights);b=optimise(explicit,weights)
        assert a['status']==b['status'] and a.get('cost')==b.get('cost');weighted+=1
    print('symbolic vs explicit:',small,'fixed vocabularies;',weighted,'weighted optima PASS',flush=True)
    for n,terms in [(8,[6,24]),(12,[6,24,96]),(16,[14,384]),(20,[6,24,96]),(24,[6,24,96]),(24,[14])]:
        rules=triangular(n,terms,True);base=(1,);pool=tuple(m for m in features(n,max(m.bit_count() for m in terms)) if m!=1)
        sym=SymbolicDirectionOracle(rules,1,0,base,pool);ts=perf_counter();a=optimise(sym,[1]*len(pool));elapsed=perf_counter()-ts
        assert a['status']=='PROVED_UNREACHABLE' and sym.verify_predicate(a['mask'],a['trace'][-1]['reachable_signatures'])
        assert a['cost']==len(terms) # disjoint monomials, lower bound follows from essential variables/degree or optimiser
        row=dict(n=n,terms=terms,pool=len(pool),cost=a['cost'],chosen=[pool[i] for i in bits(a['mask'])],queries=len(a['trace']),rule_checks=sym.checks,counterexamples=sym.counterexamples,peak_terms=sym.peak_terms,elapsed_seconds=elapsed,certificate=a)
        records.append(row);print('symbolic',n,'states',2**n,'pool',len(pool),'chosen',row['chosen'],'queries',row['queries'],'rule checks',sym.checks,'seconds',round(elapsed,3),flush=True)
    with open('symbolic_results.json','w') as f:json.dump(dict(fixed_vocabularies=small,weighted_optima=weighted,large=records),f,indent=2)
if __name__=='__main__':main()
