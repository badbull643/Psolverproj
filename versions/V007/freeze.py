"""Frozen seeds and family parameters. No search-result filtering."""
import random,json,hashlib
from pathlib import Path
from engine import syndrome
ROOT=Path(__file__).parent

def build():
    tasks=[]
    for f in ('graph','hyper','cluster'):
        for j in range(12):
            rng=random.Random(71000+1000*('graph','hyper','cluster').index(f)+j)
            # first 4 development, next 8 test. Last 2 test tasks larger; not selected by difficulty.
            m,n=(16,32) if f=='graph' else (23,40)
            if j>=10:m,n=(24,52) if f=='graph' else (38,76)
            cols=set()
            while len(cols)<n:
                if f=='graph':v=rng.sample(range(m),2)
                elif f=='hyper':v=rng.sample(range(m),rng.choice((3,4,5)))
                else:
                    # Local overlapping blocks with occasional cross-block terms.
                    b=rng.randrange(3);pool=list(range(b*m//3,(b+1)*m//3));v=rng.sample(pool if rng.random()<.82 else range(m),rng.choice((3,4)))
                cols.add(sum(1<<i for i in v))
            cols=sorted(cols);rng.shuffle(cols)
            k=6 if j<10 else 9
            x=sum(1<<i for i in rng.sample(range(n),k));s=syndrome(cols,x)
            if not s: # deterministic nonzero endpoint; no difficulty-based filtering
                x=1;s=cols[0]
            bound=k if j%4!=3 else k-2
            tasks.append(dict(id=f'{f[0].upper()}{j+1:02}',family=f,split='dev' if j<4 else 'test',rows=m,columns=cols,target=s,bound=bound,construction=x))
    return dict(version='ambiguity-v7-1',caps=[30000,300000],affine_cap=1<<20,tasks=tasks)
if __name__=='__main__':
    p=ROOT/'protocol.json';p.write_text(json.dumps(build(),indent=2)+'\n');print(hashlib.sha256(p.read_bytes()).hexdigest())
