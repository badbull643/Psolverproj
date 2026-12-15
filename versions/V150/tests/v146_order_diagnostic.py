"""Post-primary order sensitivity diagnostic: enumerate EVERY ordering of
the frozen small ready populations, not selected adversarial orders."""
from itertools import permutations
from collections import Counter
from v146_experiment import *
def main():
    f=frozen();out=[]
    for case in f['meta_cases']:
        z=read(ROOT/('meta_'+case['id']+'_primitive.json'))
        rows=R.decode(z['snapshot']);claims=[r[Q.DESC][Q.LOCKS] for r in rows]
        universe={v:i for i,v in enumerate(sorted(set().union(*claims)))}
        masks=[sum(1<<universe[v] for v in ls) for ls in claims]
        freq=Counter()
        for order in permutations(masks):
            used=n=0
            for m in order:
                if not m&used:used|=m;n+=1
            freq[n]+=1
        truth=R.decode(z['literal']);assert max(freq)==truth
        rec=dict(case=case['id'],max=truth,distribution=sorted(freq.items()),actual_greedy=len(z['greedy']),orders=sum(freq.values()))
        out.append(rec);print(rec,flush=True)
    path=ROOT/'order_diagnostic.json'
    if '--replay' in sys.argv:assert A.canonical(out)==A.canonical(read(path));print('exact order diagnostic replay passed')
    else:save(path,out)
if __name__=='__main__':main()
