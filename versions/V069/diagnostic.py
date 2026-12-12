"""Can a simple pair be sufficient at each stage? What is the smallest counterexample?"""
from itertools import combinations
from collections import Counter
from audit import read
import json,time
from pathlib import Path
def do():
    grouped=Counter();examples=[];sums=Counter()
    E=read('expressions')
    for s in read('inputs'):
        A,b=s['A'],s['b']
        for t in s['tasks']:
            if type(t['k'])!=int:continue
            key=str(s['seed'])+'_'+str(t['k']);r=E[key]['repair'];L=t['labels']
            for a in r['log']:
                k=a['available'];w=a['mask'];words=r['words'][:k]
                def bits(i):
                    def run(u):
                        j=i
                        for h in u:j=A[h][j]
                        return b[j]
                    return tuple(run(u) for u in words)
                X=[bits(i) for i in range(len(b))]
                direct=any(X[i]==X[j] and L[i]!=L[j] for i,j in combinations(range(len(b)),2))
                grouped[s['f']+'_'+('pair' if direct else 'joint')]+=1
                if direct:continue
                # smallest even set of states with zero observed vector and two classes of odd multiplicity
                for v in range(4,w.bit_count()+1,2):
                    J=next((I for I in combinations(range(len(b)),v) if
                      all(sum(X[i][j] for i in I)%2==0 for j in range(k))
                      and sum(n%2 for n in Counter(L[i] for i in I).values())==2),None)
                    if J is not None:break
                assert J is not None
                sums[v]+=1
                examples.append(dict(key=key,words=words,observations=X,labels=L,smallest=J,chosen=a['chosen'],mask=w))
    return dict(total=grouped,minimal=sums,examples=examples)
if __name__=='__main__':
    t=time.perf_counter_ns();r=do()
    Path('diagnostic.json').write_text(json.dumps(r,sort_keys=True)+'\n')
    print(r['total'],r['minimal'],r['examples'][:1],time.perf_counter_ns()-t,'ns')
