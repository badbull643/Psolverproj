"""Small finite systems. Use a JSON file listing successors and a pair."""
import argparse,json
from pathlib import Path
from study import *
from exact import exact,evaluate
def run(obj,seeded=False):
    n=len(obj['A']);a,b=sorted(obj['pair'])
    if not 0<=a<b<n:raise ValueError('choose two distinct points')
    M=[]
    for op in 'AB':
        if len(obj[op])!=n:raise ValueError('unequal relation lengths')
        if not all(type(u)==int and 0<=u<n for x in obj[op] for u in x):raise ValueError('invalid successor')
        M.append([sum(1<<j for j in set(row)) for row in obj[op]])
    seq=[]
    if seeded:
        seq=json.loads(Path(__file__).with_name('orders.json').read_text())[str(high(M))]['seq']
    D=synth(M,seq)
    P=simulation(M);cost=audit(M,D,P)
    result=dict(pair=[a,b],initial_words=seq,operations_for_system=len(D.steps))
    if n<=16:
        words=trace_family(M)
        result['word_truth_sets']=len(words)
        result['shortest_distinguishing_word']=next((w for t,w in words.items() if (t>>a^t>>b)&1),None)
    else:result['trace_check']='skipped above 16 states'
    j=next((i for i,step in enumerate(D.steps,1) if (step[-1]>>a^step[-1]>>b)&1),None)
    if j is None:
        result['status']='No distinction in the full positive grammar. Both simulation directions hold.'
        return result
    result.update(status='Separated',formula=text(D.steps,j),tree_cost=cost[j],step=j,true_at=list(bits(D.steps[j-1][3])))
    if n<=12:
        u=reference(M).index((a,b))
        for height,k in [(False,'minimum_tree_cost'),(True,'minimum_conjunction_height')]:
            z=exact(M,1<<u,height)[0][u]
            truth,depth,size=evaluate(M,z[-1])
            assert (a in truth)!=(b in truth)
            result[k]=z[0]
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('input');p.add_argument('--learned',action='store_true')
    a=p.parse_args();print(json.dumps(run(json.loads(Path(a.input).read_text()),a.learned),indent=2))
