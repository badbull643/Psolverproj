from trial import problem,rejected,assoc
from conversion import choose,check_choice,require,rename
from copy import deepcopy
from pathlib import Path
import json

def run():
    rows=[]
    for n in range(48):
        p=problem()
        plain=p['defs'].pop()
        # Over integers, w -> -w is a bijection. No negation rules in the search.
        nested=['D','$v',['*','$u',['neg','$w']]]
        # In the second panel both operations denote integer multiplication.
        # Only one associativity law is available. Alternate the useful symbol.
        winner=1
        if n>=24:
            nested=['D','$v',['other','$u','$w']]
            winner=(n//2)%2
            p['laws']=[assoc('*' if winner else 'other')]
        p['menu']=[nested,plain][::1 if n%2==0 else -1]
        if n%4>=2:
            p['facts'].reverse()
        p=rename(p,{s:s+str(n) for s in 'abcD'})
        cert,h=choose(p)
        require(cert is not None and cert['index']==(winner ^ (n%2)))
        check_choice(p,cert)
        bad=deepcopy(cert)
        bad['index']=1-bad['index']
        rejected(check_choice,p,bad)
        rows.append([p,cert,h])
    print('48/48 menu proofs, 48 incorrect presentation indices rejected')
    print('States per attempt:',sorted(set(tuple(x[2]) for x in rows)))
    data=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)
    path=Path(__file__).with_name('choices.jsonl')
    if path.exists():
        require(path.read_text()==data)
        print('Exact menu reproduction passed')
    else:
        path.write_text(data)
if __name__=='__main__':
    run()
