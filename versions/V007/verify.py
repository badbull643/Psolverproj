"""Independent exhaustive verification on small systems, incl. equivalent row bases."""
import json,random,itertools
from engine import *
from pathlib import Path
ROOT=Path(__file__).parent

def main():
    rng=random.Random(72300);checks=0;graphs=0;systems=0
    for j in range(240):
        n=rng.randint(3,11);m=rng.randint(3,7);k=rng.randrange(n+1)
        graph=j%3==0
        cols=[sum(1<<i for i in rng.sample(range(m),2)) if graph else rng.randrange(1<<m) for _ in range(n)]
        s=rng.randrange(1<<m);t=dict(rows=m,columns=cols,target=s,bound=k)
        solutions=[x for x in range(1<<n) if syndrome(cols,x)==s];minimum=min((x.bit_count() for x in solutions),default=None);within=minimum is not None and minimum<=k
        e=affine(t,keep=True);assert e['minimum']==minimum;assert sorted(e['solutions'])==[x for x in solutions if x.bit_count()<=k]
        if graph:
            g=graph_exact(t);assert g['minimum']==minimum;graphs+=1
        mixd=mix(t,j);assert rref(equations(t),n)==rref(equations(mixd),n)
        for x in range(1<<n):assert (syndrome(cols,x)==s)==(syndrome(mixd['columns'],x)==mixd['target']);systems+=1
        for T in (t,mixd):
            for mode in ('raw','pair','canonical'):
                for part in (True,False):
                    z=search(T,mode,cap=1000000,partition=part)
                    assert z['status']!= 'unknown';assert (z['status']=='solved')==within
                    if within:assert valid(t,z['support'])
                    checks+=1
    out=dict(systems=240,exact_graphs=graphs,representation_assignments=systems,branch_checks=checks);(ROOT/'verification.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
if __name__=='__main__':main()
