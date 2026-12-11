import itertools as it
import random, json, time, statistics, resource
from sympy import Matrix

def data():
    rows=[]
    def add(name,n,outputs):
        rows.append((name,n,outputs))
    add('total',5,[([([1]*5,0)],[([1]*5,0)])])
    add('hedge',3,[([([2,1,0],0)],[([1,0,1],3)])])
    add('midpoint',2,[([([1,0],0),([0,1],0)],[([1,0],2),([0,1],2)])])
    add('conflict',2,[([([1,0],0)],[([0,1],1)])])
    add('separate',3,[([(a,0)],[(a,0)]) for a in [[1,1,0],[0,1,1]]])
    add('constant',2,[([([1,1],-2)],[([-1,-1],2)])])
    rng=random.Random(2901)
    for n in [3,5,7]:
        for t in range(12):
            def vector():
                return [rng.randrange(-2,3) for _ in range(n)]
            outputs=[]
            for _ in range(1+t%2):
                lower=[(vector(),rng.randrange(-2,3)) for _ in range(1+t%3)]
                upper=[]
                for _ in range(1+(t//3)%3):
                    b=vector()
                    limit=max(c+sum(abs(x-y) for x,y in zip(a,b)) for a,c in lower)
                    upper.append((b,limit+[-1,0,1,3,5,8][t%6]))
                outputs.append((lower,upper))
            add('generated%d_%d'%(n,t),n,outputs)
    return rows

def pairs(outputs):
    return [(a,c,b,d) for lo,hi in outputs for a,c in lo for b,d in hi]

def minimal(n,works,skip):
    result=[]
    tested=0
    for size in range(n+1):
        for indices in it.combinations(range(n),size):
            mask=sum(1<<i for i in indices)
            if skip and any(mask&m==m for m in result):
                continue
            tested+=1
            if works(mask) and not any(mask&m==m for m in result):
                result.append(mask)
    return result,tested

def solve(n,outputs,mode):
    P=pairs(outputs)
    if mode=='vertices':
        groups=[]
        for lo,hi in outputs:
            def val(a,c):
                return c+sum(i*j for i,j in zip(a,x))
            table=[]
            for index,x in enumerate(it.product([-1,1],repeat=n)):
                key=int(format(index,'0%db'%n)[::-1],2)
                table.append((key,max(val(*f) for f in lo),min(val(*f) for f in hi)))
            groups.append(table)
        def works(mask):
            for table in groups:
                bounds={}
                for key,l,u in table:
                    i=key&mask
                    if i in bounds:
                        l=max(l,bounds[i][0])
                        u=min(u,bounds[i][1])
                    if l>u:
                        return False
                    bounds[i]=(l,u)
            return True
    elif mode=='endpoint':
        def works(mask):
            for a,c,b,d in P:
                if c-d+sum(abs(x-y) if mask>>i&1 else abs(x)+abs(y)
                           for i,(x,y) in enumerate(zip(a,b)))>0:
                    return False
            return True
    else:
        constraints=[]
        for a,c,b,d in P:
            gain=[abs(x)+abs(y)-abs(x-y) for x,y in zip(a,b)]
            need=c-d+sum(map(abs,a))+sum(map(abs,b))
            constraints.append((need,gain))
        def works(mask):
            return all(sum(w for i,w in enumerate(gain) if mask>>i&1)>=need
                       for need,gain in constraints)
    return minimal(n,works,mode!='full')

def linear(outputs):
    P=pairs(outputs)
    if any(c+sum(abs(x-y) for x,y in zip(a,b))>d for a,c,b,d in P):
        return None
    candidates=[[a for a,c,b,d in P],[b for a,c,b,d in P],
                [[sorted((0,x,y))[1] for x,y in zip(a,b)] for a,c,b,d in P]]
    return [[Matrix(rows).rank(),rows] for rows in candidates]

if __name__=='__main__':
    start=time.perf_counter()
    inputs=data()
    json.dump(inputs,open('inputs.json','w'))
    modes=['vertices','endpoint','full','skip','linear']
    raw={}
    for name,n,outputs in inputs:
        records={}
        for r in range(3):
            for mode in modes[r:]+modes[:r]:
                t=time.perf_counter_ns()
                answer=linear(outputs) if mode=='linear' else solve(n,outputs,mode)
                elapsed=time.perf_counter_ns()-t
                record=records.setdefault(mode,[answer,[]])
                assert record[0]==answer
                record[1].append(elapsed)
        assert all(records[m][0][0]==records['skip'][0][0] for m in modes[:-1])
        raw[name]=records
    json.dump(raw,open('raw.json','w'))
    for mode in modes:
        print(mode,sum(statistics.median(d[mode][1]) for d in raw.values())/1e6,
              sum(d[mode][0][1] for d in raw.values()) if mode!='linear' else '')
    print('seconds and KiB',time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
