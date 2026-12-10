"""Separate structural transfer test: adjacent swaps; no planted formula supplied."""
import json,time
from discover import *
from run_tests import exhaustive_verify,bfs

def swap_rules(n):
    rules=[]
    for i in range(n-1):
        o=list(identity(n));o[i],o[i+1]=o[i+1],o[i];rules.append(Rule(tuple(o)))
    return rules

def main():
    results=[]
    for n,a,b in [(8,1,2),(8,2,4),(8,1,5),(8,3,7),(10,2,6),(10,4,8)]:
        rules=swap_rules(n); s=(1<<a)-1;t=(1<<b)-1
        required=(abs(a-b)&-abs(a-b));attempts=[]
        for d in range(1,required+1):
            r=synth(n,d,rules,s,t); attempts.append(r)
            assert (r['status']=='PROVED_UNREACHABLE')==(d==required)
        assert set(r['polynomial'])=={m for m in features(n,required) if m.bit_count()==required}
        exhaustive_verify(n,rules,s,t,r['polynomial'])
        status,visited,checks=bfs(rules,s,t); assert not status
        results.append(dict(n=n,weights=[a,b],required_degree=required,attempts=attempts,bfs_states=visited,bfs_rule_checks=checks))
        print(n,a,b,'min_degree',required,'terms',len(r['polynomial']),'rounds',sum(x['rounds'] for x in attempts),flush=True)
    for n in [8,10]:
        rules=swap_rules(n); s=7;t=7<<(n-3)
        r=synth(n,4,rules,s,t); assert r['status']=='NO_CONSERVATION_SEPARATOR' and bfs(rules,s,t)[0]
    with open('transfer_results.json','w') as f:json.dump(results,f,indent=2)
    print('PASS: 6 transfer cases, 2 reachable controls')
if __name__=='__main__':main()
