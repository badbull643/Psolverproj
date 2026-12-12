"""Try the frozen V53 test library on a finite relation pair, labelled 0 to n-1."""
import argparse,json
from pathlib import Path
from itertools import combinations
from grammar import nodes,name,order
def run(data,budget):
    R,S=data['R'],data['S']
    n=len(R)
    if not n or len(S)!=n:raise ValueError('supply two lists of equal positive length')
    if not all(isinstance(row,list) and all(type(x)==int and 0<=x<n for x in row) for rel in (R,S) for row in rel):
        raise ValueError('each row must list zero-based destinations')
    V={0:[{x} for x in range(n)],1:list(map(set,R)),2:list(map(set,S))}
    kind='other'
    if all(len(row)==1 for k in [1,2] for row in V[k]):
        kind='bijection' if all(len(set.union(*V[k]))==n for k in [1,2]) else 'function'
    M=json.loads(Path(__file__).with_name('orders.json').read_text())
    seq=order if budget=='full' else M[kind]['seq'][:int(budget)]
    pairs={p for p in combinations(range(n),2) if all((p[0] in V[k][p[0]])==(p[1] in V[k][p[1]]) for k in (1,2))}
    initial=len(pairs);gains=[];work=0
    for t in seq:
        if not pairs:break
        op,a,*b=nodes[t];A=V[a];work+=1
        if op=='~':Z=[{i for i,row in enumerate(A) if j in row} for j in range(n)]
        elif op=='&':Z=[x&y for x,y in zip(A,V[b[0]])]
        else:Z=[{j for i in row for j in V[b[0]][i]} for row in A]
        V[t]=Z
        hit={p for p in pairs if (p[0] in Z[p[0]])!=(p[1] in Z[p[1]])}
        if hit:
            gains.append(dict(step=work,expression=name(t),true_on=[x for x in range(n) if x in Z[x]],newly_separated=sorted(hit)))
            pairs-=hit
    return dict(kind=kind,initial_ties=initial,operations=work,separated=initial-len(pairs),gains=gains,unresolved=sorted(pairs))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('input');p.add_argument('--budget',choices=['4','16','64','full'],default='16')
    a=p.parse_args();print(json.dumps(run(json.loads(Path(a.input).read_text()),a.budget),indent=2))
