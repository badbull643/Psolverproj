"""Freeze fresh synthetic systems. No solver results used to select instances."""
import random,json,hashlib,itertools
from pathlib import Path
P=Path(__file__).parent

def xor(xs):
    z=0
    for x in xs:z^=x
    return z

def mix_rows(rows,r,field):
    rows=[list(a) if field=='Z' else a for a in rows]
    for _ in range(8*len(rows)):
        i,j=r.sample(range(len(rows)),2)
        if field=='Z':
            s=r.choice([-1,1]);rows[i]=[a+s*b for a,b in zip(rows[i],rows[j])]
        else:rows[i]^=rows[j]
    r.shuffle(rows);return rows

def parity(x):return x.bit_count()%2

def int_task(i,r):
    k=3+i%2;w=5+i%3;n=k*w; x=[r.randrange(3) for _ in range(n)];rows=[]
    for b in range(k):
        for j in range(3):
            a=[0]*n
            for v in range(b*w,(b+1)*w):a[v]=r.choice([-3,-2,-1,1,2,3])
            if i%4==1 and b==0 and j==0:a=[2*v for v in a]
            y=sum(a*v for a,v in zip(a,x));rows.append(a+[y+(i%4==1 and b==0 and j==0)])
    if i%4==3:
        a=[0]*n
        for b in range(k):a[b*w+r.randrange(w)]=r.choice([-2,-1,1,2])
        rows.append(a+[sum(a*v for a,v in zip(a,x))])
    perm=list(range(n));r.shuffle(perm); rows=[[a[v] for v in perm]+[a[-1]] for a in rows];x=[x[v] for v in perm]
    return dict(id=f'I{i+1:02}',family='integer',n=n,original=rows,mixed=mix_rows(rows,r,'Z'),bound=2,truth='no' if i%4==1 else 'yes',witness=None if i%4==1 else x,kind='coupled' if i%4==3 else 'independent')

def bool_task(i,r):
    k=3+i%2;w=5+i%3;n=k*w;x=r.getrandbits(n);terms=[0]+[1<<v for v in range(n)]+[(1<<a)|(1<<b) for a in range(n) for b in range(a+1,n)];idx={v:j for j,v in enumerate(terms)};rows=[]
    def poly(ms,y=None):
        p=xor(1<<idx[m] for m in ms)
        return p ^ (sum((x&m)==m for m in ms)%2 if y is None else y)
    for b in range(k):
        vs=list(range(b*w,(b+1)*w));pool=[1<<v for v in vs]+[(1<<a)|(1<<c) for a,c in itertools.combinations(vs,2)]
        if i%4==1 and b==0:
            a,c=1<<vs[0],1<<vs[1]; rows.extend([poly([a,c],1),poly([a|c],1)])
        else:
            for _ in range(3):rows.append(poly(r.sample(pool,5)))
    if i%4==3:
        v=[b*w+r.randrange(w) for b in range(k)];rows.append(poly([(1<<a)|(1<<c) for a,c in zip(v,v[1:])]))
    perm=list(range(n));r.shuffle(perm)
    def tr(m):return sum(1<<perm[v] for v in range(n) if m>>v&1)
    rows=[xor(1<<idx[tr(m)] for j,m in enumerate(terms) if p>>j&1) for p in rows];x=tr(x)
    return dict(id=f'B{i+1:02}',family='boolean',n=n,terms=terms,original=rows,mixed=mix_rows(rows,r,'F2'),truth='no' if i%4==1 else 'yes',witness=None if i%4==1 else x,kind='coupled' if i%4==3 else 'independent')

def reach_task(i,r):
    k=3+i%2;w=5+i%3;n=k*w;actions=[]
    for b in range(k):
        for j in range(w):
            # Directed guard: previous bit must be 1; first bit free except a locked negative block.
            guard=(1<<(b*w+j-1)) if j else 0
            val=1 if j else 0
            if i%4==1 and b==0 and j==0:guard=1<<(b*w+1);val=1
            if i%4==3 and b>0 and j==0:guard=1<<(b*w-1);val=1
            actions.append([1<<(b*w+j),guard,val])
        # Dependent effect (two toggles), guard within block. Negative block cannot start.
        a=b*w+w-2;c=b*w+w-1;actions.append([(1<<a)|(1<<c),1<<(b*w),1])
    start=0;target=0
    # all-ones target in each block is reached by increasing-order single toggles on positive cases
    for b in range(k):target|=((1<<w)-1)<<(b*w)
    # scramble coordinates by reversible elementary map; conjugate guards contravariantly
    ma=[a[:] for a in actions];mt=target;ops=[]
    for _ in range(12*n):
        a,b=r.sample(range(n),2);ops.append([a,b])
        if mt>>b&1:mt^=1<<a
        for z in ma:
            if z[0]>>b&1:z[0]^=1<<a
            if z[1]>>a&1:z[1]^=1<<b
    return dict(id=f'R{i+1:02}',family='reach',n=n,original=actions,mixed=ma,start=0,target=target,mixed_target=mt,coordinate_ops=ops,truth='no' if i%4==1 else 'yes',kind='coupled' if i%4==3 else 'independent')

def main():
    tasks=[fn(i,random.Random(823900+f*1000+i)) for f,fn in enumerate([int_task,bool_task,reach_task]) for i in range(12)]
    protocol=dict(version='representation-v8-1',limits={'integer':60000,'boolean':20000,'reach':12000},methods={'integer':['raw','canonical','factored'],'boolean':['raw','canonical','factored'],'reach':['raw','span','factored']},tasks=tasks,notes='All tasks retained. Hidden original form and grading witnesses withheld from mixed solvers. Raw and canonical do not factor, factored uses same local solver. Raw factor control included separately.')
    p=P/'protocol.json';p.write_text(json.dumps(protocol,indent=2)+'\n');(P/'PROTOCOL.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  protocol.json\n')
if __name__=='__main__':main()
