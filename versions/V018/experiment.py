import itertools as it,random,json,time,collections,hashlib
from pathlib import Path
P=json.loads(Path('protocol.json').read_text());CAP=P['cap'];RCAP=P['call_cap']
def norm(c):return tuple(sorted(set(c),key=lambda x:(abs(x),x)))
def vs(cs):return {abs(x) for c in cs for x in c}
def sat(cs,m):return all(any(m.get(abs(x),False)==(x>0) for x in c) for c in cs)
def flat(gs):return tuple(c for g in gs for c in g)
def groups(cs,k=4):return tuple(tuple(cs[i*len(cs)//k:(i+1)*len(cs)//k]) for i in range(k))
def xor(a,b,c):return tuple(norm(-v if bit else v for v,bit in zip((a,b,c),bits)) for bits in it.product((0,1),repeat=3) if bits[0]^bits[1]^bits[2])
def parity(n,compatible):
    gs=[]
    for side in (0,1):
        last=1;cs=[]
        for j in range(2,n+1):
            new=n+side*(n-1)+j-1;cs.extend(xor(last,j,new));last=new
        cs.append((last if side and not compatible else -last,));gs.extend(groups(cs,2))
    return tuple(gs)
def chain(n,broken):
    cs=[(1,)]+[(-i,i+1) for i in range(1,n) if not(broken and i==n//2)]+[(-n,)];cs += [(-i,i+1) for i in range(n+1,n+1+n//2)];return groups(cs)
def cycle(n):
    cs=[]
    for i in range(1,n+1):
        j=i%n+1;cs.extend([(i,j),(-i,-j)])
    return groups(cs)
def php(n,p):
    def v(i,h):return i*n+h+1
    cs=[tuple(v(i,h) for h in range(n)) for i in range(p)]
    for h in range(n):cs.extend((-v(i,h),-v(j,h)) for i,j in it.combinations(range(p),2))
    return groups(cs)
def instances():
    out=[]
    def add(name,gs,e):out.append(dict(name=name,groups=gs,expected=e))
    for n in P['parity_conflict']:add(f'parity_unsat_{n}',parity(n,False),'UNSAT')
    for n in P['parity_compatible']:add(f'parity_sat_{n}',parity(n,True),'SAT')
    for n in P['chain']:add(f'chain_{n}',chain(n,False),'UNSAT')
    for n in P['broken']:add(f'broken_{n}',chain(n,True),'SAT')
    for n in P['cycle']:add(f'cycle_{n}',cycle(n),'UNSAT' if n%2 else 'SAT')
    for n in P['php']:add(f'php_{n}',php(n,n+1),'UNSAT')
    for n in P['php_equal']:add(f'php_sat_{n}',php(n,n),'SAT')
    r=random.Random(P['random']['seed'])
    for i in range(P['random']['cases']):
        cs=[norm(v*r.choice((-1,1)) for v in r.sample(range(1,13),3)) for _ in range([40,55][i%2])];add(f'random_{i}',groups(cs),None)
    return out
class Cap(Exception):pass
class Meter:
    def __init__(self):self.c=collections.Counter();self.events=[];self.depth=0
    def add(self,k,n=1):
        self.c[k]+=n
        if self.c['literal_inspections']+self.c['resolution_pairs']>CAP or self.c['recursive_calls']>RCAP:raise Cap

def dpll(cs,m):
    m.add('oracle_calls');allv=vs(cs)
    def search(cs,a):
        m.add('dpll_nodes')
        while True:
            units=[];reduced=[]
            for c in cs:
                rem=[];ok=False
                for x in c:
                    m.add('literal_inspections');v=abs(x)
                    if v in a:
                        if a[v]==(x>0):ok=True;break
                    else:rem.append(x)
                if ok:continue
                if not rem:return None
                reduced.append(tuple(rem))
                if len(rem)==1:units.append(rem[0])
            if not reduced:return a
            if not units:break
            for x in units:
                if abs(x) in a and a[abs(x)]!=(x>0):return None
                a[abs(x)]=x>0
            cs=reduced
        counts=collections.Counter();minlen=min(map(len,reduced))
        for c in reduced:
            if len(c)==minlen:counts.update(c)
        lit=max(counts,key=lambda x:(counts[x]+counts[-x],counts[x],-abs(x),x))
        for x in (lit,-lit):
            b=dict(a);b[abs(x)]=x>0;ans=search(reduced,b)
            if ans is not None:return ans
        return None
    a=search(cs,{})
    return None if a is None else {v:a.get(v,False) for v in sorted(allv)}
def dp(cs,m):
    C=set(map(frozenset,cs))
    while C:
        if frozenset() in C:return 'UNSAT'
        pos=collections.Counter();neg=collections.Counter()
        for c in C:
            for l in c:m.add('literal_inspections');(pos if l>0 else neg)[abs(l)]+=1
        v=min(set(pos)|set(neg),key=lambda x:(pos[x]*neg[x],pos[x]+neg[x],x));P=[c for c in C if v in c];N=[c for c in C if -v in c];C.difference_update(P);C.difference_update(N);m.add('eliminated_variables')
        for p in P:
            for n in N:
                m.add('resolution_pairs');r=(p-{v})|(n-{-v});m.add('literal_inspections',len(r))
                if any(-x in r for x in r):continue
                if not r:return 'UNSAT'
                C.add(r)
    return 'SAT'
def rec(gs,m,shrink,depth=0):
    m.add('recursive_calls');m.depth=max(m.depth,depth)
    if len(gs)<=1:return dpll(flat(gs),m)
    cut=len(gs)//2;ag=gs[:cut];A=flat(ag);B=flat(gs[cut:]);shared=sorted(vs(A)&vs(B));learn=[]
    while True:
        b=dpll(B+tuple(learn),m)
        if b is None:
            m.events.append(dict(type='terminal',A=A,B=B,learn=learn,depth=depth));return None
        cube=tuple(v if b[v] else -v for v in shared)
        sub=ag[:-1]+(ag[-1]+tuple((x,) for x in cube),)
        a=rec(sub,m,shrink,depth+1)
        if a is not None:
            ans=dict(b);ans.update(a);assert sat(A+B,ans);return ans
        core=list(cube)
        if shrink:
            for x in cube:
                trial=[y for y in core if y!=x]
                if dpll(A+tuple((y,) for y in trial),m) is None:core=trial
        lemma=norm(-x for x in core);assert lemma not in learn
        m.events.append(dict(type='lemma',A=A,B=B,cube=cube,core=core,lemma=lemma,depth=depth,b=b,prior=list(learn)))
        m.add('learned_lemmas');m.add('learned_literals',len(lemma));learn.append(lemma)
def main():
    assert hashlib.sha256(Path('protocol.json').read_bytes()).hexdigest()==Path('PROTOCOL.sha256').read_text().split()[0]
    data=instances();Path('instances.json').write_text(json.dumps(data,indent=1));methods=P['methods'];results=[]
    for rep in range(P['repetitions']):
        for inst in data:
            gs=inst['groups'];cs=flat(gs)
            for name in methods[rep%4:]+methods[:rep%4]:
                m=Meter();t=time.perf_counter();a=None
                try:
                    if name=='elimination':status=dp(cs,m)
                    else:
                        a=dpll(cs,m) if name=='dpll' else rec(gs,m,name=='recursive_core');status='UNSAT' if a is None else 'SAT'
                except Cap:status='CAPPED'
                elapsed=(time.perf_counter()-t)*1000
                if a is not None:assert sat(cs,a)
                if inst['expected'] and status!='CAPPED':assert status==inst['expected'],(inst['name'],name,status)
                results.append(dict(name=inst['name'],method=name,rep=rep,status=status,ms=elapsed,counts=dict(m.c),depth=m.depth,events=m.events if rep==0 else [],model=a if rep==0 else None))
            print(rep,inst['name'],[(x['method'],x['status'],round(x['ms'],1)) for x in results[-4:]],flush=True)
        Path('results.json').write_text(json.dumps(results,separators=(',',':')))
if __name__=='__main__':main()
