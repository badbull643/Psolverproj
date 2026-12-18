from editor_adapt import *
from compare_b import compare
from reuse_tree import learn,decide
from blindspot import subprofiles
from time import perf_counter
from functools import lru_cache

def profile(f,m):
    m['profile_reads']+=len(f)**2 # full scan budget, even on early exit
    ans=subprofiles(f)
    if ans is None:return None
    m['profile_reads']+=4*len(f)*(len(f)-1)
    return ans

@lru_cache(None)
def compile_law(t):
    # Compile an ordered universal equation into a tuple-based evaluator.
    names=[]
    while t.op=='A':
        names.append(t.args[0].atom)
        t=t.args[1]
    insist(t.op=='=')
    def expr(node):
        if node.kind=='atom':return names.index(node.atom)
        insist(node.op=='F')
        return tuple(map(expr,node.args))
    return len(names),expr(t.args[0]),expr(t.args[1])

def truth(t,f,m):
    n,l,r=compile_law(t)
    reads=0
    def val(e):
        nonlocal reads
        if type(e)==int:return vs[e]
        reads+=1
        return f[val(e[0])][val(e[1])]
    for vs in product(range(len(f)),repeat=n):
        if val(l)!=val(r):
            m['cell_reads']+=reads
            return False
    m['cell_reads']+=reads
    return True

class Observation:
    def __init__(self,a,pair):
        self.a=a
        self.pair=pair
        self.cache={}
    def __call__(self,q,m):
        m['questions']+=1
        if q.op=='profiles':
            l,r=[profile(f,m) for f in self.pair]
            if l is None or r is None:return 2
            return int(self.a.datum(l) is self.a.datum(r))
        return self.inspect(q.args[0],m)
    def inspect(self,t,m):
        m['pairs']+=1
        if t not in self.cache:
            self.cache[t]=sum(int(truth(t,f,m))<<k for k,f in enumerate(self.pair))
        return self.cache[t]

def laws(a,g):
    return sorted({canonical(a,x,y) for x,y in combinations(expand(a,g,2),2)},key=lambda t:repr(raw(t)))

def history(a):
    p4=read('editor_holdout.json')
    p5=read('editor_adapt.json')
    for n,tables,panels,names in [(4,list(conservative(4)),list(p4.values()),['compose','warm']),
                                 (5,sample5(),[r['original'] for r in p5],['cold','frozen'])]:
        for panel in panels:
            for i,q in enumerate(panel['requests']):
                g,x,y=a.unpack(q).args
                pair=tables[x.atom],tables[y.atom]
                req=a.call('distinguish',g,*map(a.datum,pair))
                receipts=[]
                for key in names:
                    row=panel[key]['rows'][i]
                    prog=a.unpack(row['program']) if row.get('program') else a.atom(None)
                    law=make(a,row['law']) if row.get('law') else a.atom(None)
                    receipts.append(a.call('receipt',req,a.atom(key),a.atom(row['solved']),
                                     a.atom(row['stats']['law_comparisons']),prog,law))
                yield pair,receipts

def fit():
    a=Arena()
    seed=start(a,load_c1(a))
    rows=[]
    history_b=[]
    counts=Counter()
    costs=Counter()
    m=Counter()
    for pair,(left,right) in history(a):
        # Compare receipt fields as B objects. Extract the two route outcomes.
        report=compare(a,left,right)
        l,r=report.args[:2]
        insist(l.args[0] is r.args[0])
        def score(t):
            return (t.args[2].atom,-t.args[3].atom)
        x,y=score(l),score(r)
        m['cold']-=x[1]
        m['frozen']-=y[1]
        m['saved_cheaper']+=y>x
        m['oracle']-=max(x,y)[1]
        m['ties']+=x==y
        # CP86's success flags denote strict cost wins here.
        rows.append((Observation(a,pair),x>y,y>x,-x[1],-y[1]))
        history_b.append(a.call('experience',report,a.atom(int(y>x))))
        for item in (left,right):
            if item.args[2].atom:counts[item.args[-1]]+=1
    archive=a.call('history',*history_b)
    insist(a.unpack(a.pack(archive)) is archive)
    evidence=a.seq(*sorted(counts,key=lambda k:(-counts[k],repr(raw(k)))))
    base=[a.call('profiles')]+[a.call('probe',t) for t in laws(a,seed)]
    results={}
    print('training',m,'laws',len(evidence.args))
    for tag,qs in [('cheap',base),('expanded',base+[a.call('probe',t) for t in evidence.args])]:
        trace=[]
        met=Counter()
        tree=learn(a,qs,[(Observation(a,o.pair),*rest) for o,*rest in rows],0,3,met,trace)
        training=Counter()
        for o,*rest in rows:
            k=decide(tree,Observation(a,o.pair),None,training)
            training['chosen']+=rest[2+k]
            training['use']+=k
        results[tag]=dict(fit=dict(met),application=dict(training))
        print(tag,raw(tree),results[tag])
        results[tag]['tree']=a.pack(tree)
    save('reuse_model.json',dict(rows=len(rows),cost=dict(m),trees=results,
                                evidence=a.pack(evidence),frequencies=[counts[k] for k in evidence.args]))
    save('reuse_history.json',a.pack(archive))
if __name__=='__main__':fit()
