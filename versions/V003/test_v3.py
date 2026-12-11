from v3 import *

def reference(t,bits):
    return sum(bits)<=t['k'] and all(sum(bits[i] for i in range(t['n']) if (a>>i)&1)%2==b for a,b in t['rows'])

def all_solutions(t):
    # Independent enumeration of all sparse supports, not used by the decoder.
    sols=[]
    for size in range(t['k']+1):
        for support in itertools.combinations(range(t['n']),size):
            p=tuple(int(i in support) for i in range(t['n']))
            if reference(t,p):sols.append(p)
    return sols

def test():
    rng=random.Random(994501);pr=protocol();tasks=list(pr['tasks'])
    # Include unsatisfiable and degenerate systems; last row need not be separation in these test fixtures.
    for i in range(100):
        n=rng.randrange(2,8);k=rng.randrange(n+1)
        tasks.append({'n':n,'k':k,'rows':[[rng.randrange(1<<n),rng.randrange(2)] for _ in range(rng.randrange(1,n+3))]})
    prefix_count=cert_count=unknown_dead=0;kinds={};sol_counts={}
    for t in tasks:
        sols=all_solutions(t);live={s[:i] for s in sols for i in range(t['n']+1)}
        if 'id'in t:sol_counts[t['id']]=len(sols);assert sols
        for d in range(t['n']+1):
            for p in itertools.product((0,1),repeat=d):
                cert,lb=assess(t,p);prefix_count+=1
                if cert:
                    assert replay(t,p,cert) and p not in live,(t,p,cert)
                    cert_count+=1;kinds[cert['kind']]=kinds.get(cert['kind'],0)+1
                elif p not in live:unknown_dead+=1
                if p in live:assert lb<=min(sum(s) for s in sols if s[:d]==p)
                if d==t['n']:assert valid(t,p)==reference(t,p)==(p in live);assert (cert is None)==(p in live)
    print('prefixes',prefix_count,'certificates',cert_count,'kinds',kinds,'unpruned dead prefixes',unknown_dead,'solutions',sol_counts)
    runs=[]
    for mode in ('neutral','attractor'):
        for t in pr['tasks']:
            for seed in range(20):
                for arm in ARMS+('S',):
                    r=run_one(t,arm,Toy('neutral' if arm=='S' else mode),seed,pr['budget']);r['mode']=mode
                    assert r['decisions']<=pr['budget']
                    assert r['success']==(r['answer'] is not None)
                    if r['success']:assert reference(t,r['answer'])
                    if arm!='A':assert not r['duplicate_candidates']
                    prefixes=set()
                    for e in r['trace']:
                        if 'prefix' in e:
                            pp=tuple(e['prefix'])
                            if arm!='A':assert pp not in prefixes
                            prefixes.add(pp)
                            for b,c in e['excluded'].items():assert replay(t,pp+(int(b),),c)
                    runs.append(r)
        print(mode,json.dumps(summary([r for r in runs if r['mode']==mode]),sort_keys=True))
    # Model-free exact search baseline, with support-enumeration charged independently.
    exact=[]
    for t in pr['tasks']:
        st=time.perf_counter_ns();sol=all_solutions(t);exact.append({'task':t['id'],'solutions':len(sol),'first':sol[0],'wall_ns':time.perf_counter_ns()-st,'candidate_supports':sum(math.comb(t['n'],i) for i in range(t['k']+1))})
    print('exact solver:',exact)
    result={'prefix_checks':prefix_count,'replayed_certificates':cert_count,'kinds':kinds,'unpruned_dead_prefixes':unknown_dead,'solutions':sol_counts,'toy_runs':len(runs),'summaries':{m:summary([r for r in runs if r['mode']==m]) for m in ('neutral','attractor')},'exact_solver':exact}
    (ROOT/'offline_results.json').write_text(json.dumps(result,indent=2)+'\n')
    with (ROOT/'offline_traces.jsonl').open('w') as f:
        for r in runs:f.write(json.dumps(r)+'\n')
    print('PASS (offline only; no Qwen inference)')

if __name__=='__main__':test()
