import json, random, hashlib
from pathlib import Path
from itertools import product

def table(scope, allowed): return dict(kind='table',scope=list(scope),allowed=[list(t) for t in allowed])
def linear(scope, coeff, rhs, mod=None): return dict(kind='mod' if mod else 'sum',scope=list(scope),coeff=list(coeff),rhs=rhs,mod=mod)
def case(name,n,d,f,group): return dict(id=name,n=n,d=d,factors=f,group=group)
def grid(r,c,d,kind):
    edges=[(i*c+j,(i+1)*c+j) for i in range(r-1) for j in range(c)]+[(i*c+j,i*c+j+1) for i in range(r) for j in range(c-1)]
    allowed=[(a,b) for a,b in product(range(d),repeat=2) if (not(a==b==1) if kind=='independent' else a!=b)]
    return case(f'{kind}-{r}x{c}',r*c,d,[table(e,allowed) for e in edges],'standard')
def domino(r,c):
    edges=[(i*c+j,(i+1)*c+j) for i in range(r-1) for j in range(c)]+[(i*c+j,i*c+j+1) for i in range(r) for j in range(c-1)]
    return case(f'domino-{r}x{c}',len(edges),2,[linear([i for i,e in enumerate(edges) if v in e],[1]*sum(v in e for e in edges),1) for v in range(r*c)],'standard')
cs=[grid(4,5,2,'independent'),grid(6,6,2,'independent'),grid(4,4,3,'colour'),grid(5,5,3,'colour'),domino(4,4),domino(4,6),domino(6,6)]
for n in (16,24,36): cs.append(case(f'partition-{n}',n,2,[linear(range(n),range(1,n+1),n*(n+1)//4)],'standard'))
for seed in range(91200,91212):
    r=random.Random(seed); n=18; typ=(seed-91200)//4
    if typ==0:
        # Connected chain of overlapping 6-variable constraints, no independent product.
        fs=[linear(range(i,i+6),[r.randint(1,3) for _ in range(6)],r.randrange(3),3) for i in range(0,13,3)]
    elif typ==1:
        fs=[linear(range(n),[r.randint(1,7) for _ in range(n)],r.randrange(m),m) for m in (5,7,11)]
    else:
        # Dense crossing controls, no planted separator; random extensional predicates.
        fs=[table(sorted(r.sample(range(n),7)),[t for t in product(range(2),repeat=7) if r.random()<.75]) for _ in range(8)]
    # Relabel all synthetic coordinates to remove generator ordering advantage.
    p=list(range(n)); r.shuffle(p)
    for f in fs: f['scope']=[p[v] for v in f['scope']]
    cs.append(case(f'random-{seed}',n,2,fs,['local','modular','dense'][typ]))
protocol=dict(version='V9',cases=cs,cap=200000,cap_definition='candidate branch attempts or dense VE assignment cells, independent per arm; preprocessing separately timed; cap not equivalent compute',arms=['VE-minfill','memo-natural','memo-discovered','quotient-natural','quotient-discovered'],order='greedy minimum number of still-live assigned variables; tie by number of newly opened factors then variable ID; VE min-fill independently',notes='standard mathematical tasks are familiar, not blind external benchmark; random seeds fixed before solver runs; all cases retained; count and all unary marginal counts for quotient, count only for baselines; no timing claim across unequal outputs')
p=Path('protocol.json'); p.write_text(json.dumps(protocol,indent=2)+'\n'); Path('PROTOCOL.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  protocol.json\n')
