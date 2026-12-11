"""Search-relation extension: exact minimum one-way message count under slack."""
from itertools import combinations
from functools import lru_cache
from pathlib import Path
import json,math,time
P=Path(__file__).parent;protocol=json.loads((P/'WITNESS_PROTOCOL.json').read_text())
def solve(n,k,t):
    t0=time.perf_counter();A=list(map(frozenset,combinations(range(n),k)));C=list(map(frozenset,combinations(range(n),t)));covers=[sum(1<<i for i,a in enumerate(A) if c<=a) for c in C];choices=[[j for j,c in enumerate(C) if c<=a] for a in A];total=(1<<len(A))-1;states=0;prunes=0
    # Greedy cover: an upper bound, always exists. Used only for comparison.
    rem=total;greedy=[]
    while rem:
        j=max(range(len(C)),key=lambda j:(rem&covers[j]).bit_count());greedy.append(j);rem&=~covers[j]
    @lru_cache(None)
    def opt(rem):
        nonlocal states,prunes
        states+=1
        if states>protocol['state_cap_per_case']:raise OverflowError
        if not rem:return ()
        p=(rem&-rem).bit_length()-1;best=None
        for j in sorted(choices[p],key=lambda j:-(rem&covers[j]).bit_count()):
            new=rem&~covers[j]
            # At least ceil(number uncovered / best cover size) more cores.
            mx=max(((new&c).bit_count() for c in covers),default=0)
            lb=(new.bit_count()+mx-1)//mx if mx else 0
            if best is not None and 1+lb>=len(best):prunes+=1;continue
            v=(j,)+opt(new)
            if best is None or len(v)<len(best):best=v
        return best
    try:exact=opt(total);status='exact'
    except OverflowError:exact=tuple(greedy);status='capped'
    assert all(any(C[j]<=a for j in exact) for a in A)
    r=n-t+1;B=list(map(frozenset,combinations(range(n),r)));checks=0
    for a in A:
        c=next(C[j] for j in exact if C[j]<=a)
        for b in B:assert c&b and c&b<=a&b;checks+=1
    return {'n':n,'k':k,'r':r,'t':t,'status':status,'message_classes':len(exact),'bits':(len(exact)-1).bit_length(),'full_set_classes':len(A),'full_set_bits':(len(A)-1).bit_length(),'greedy_classes':len(greedy),'lower_count_bound':math.ceil(len(A)/math.comb(n-t,k-t)),'chosen_cores':[sorted(C[j]) for j in exact],'states':states,'prunes':prunes,'witness_checks':checks,'elapsed_ms':round((time.perf_counter()-t0)*1000,3)}
if __name__=='__main__':
    rows=[solve(n,k,t) for n in protocol['holes'] for k in range(1,n+1) for t in range(1,k+1)];print('cases',len(rows),'capped',sum(r['status']!='exact' for r in rows),'witness_checks',sum(r['witness_checks'] for r in rows),'states',sum(r['states'] for r in rows),'greedy suboptimal',sum(r['greedy_classes']>r['message_classes'] for r in rows));print('n6 k3',[(r['r'],r['message_classes'],r['bits'],r['greedy_classes']) for r in rows if r['n']==6 and r['k']==3]);(P/'witness_results.json').write_text(json.dumps(rows,indent=2)+'\n')
