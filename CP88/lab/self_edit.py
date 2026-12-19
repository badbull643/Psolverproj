"""Edit a small B grammar. No prior winning expression or algebraic test is read."""
from collections import deque
from itertools import product,combinations
from lab import Arena,raw,make,sites,put
from grow import load_c1,packed,requests
from verdicts import small
from learn_concept import save,insist

def start(a,c1):
    seed=next(t for _,t in sites(c1) if len(t.args)==2 and all(x.kind=='atom' for x in t.args))
    v=a.call('ref',a.atom(0))
    t=a.call('ref',a.atom(1))
    return a.call('grammar',a.call('rule',v,*seed.args),
                  a.call('rule',t,v,a.call(seed.op,v,v)))

def edits(a,g):
    refs=list(dict.fromkeys(b for _,b in sites(g) if b.op=='ref'))
    for i,rule in enumerate(g.args):
        for j,prod in enumerate(rule.args[1:],1):
            if prod.kind=='atom':
                # Clone one terminal, giving the clone a previously unused name.
                used={b.atom for _,b in sites(g) if b.kind=='atom'}
                k=0
                while 'v'+str(k) in used:k+=1
                changed=a.call(rule.op,*rule.args,a.atom('v'+str(k)))
                yield ('fresh',i,j,'v'+str(k)),put(a,g,(i,),changed)
            else:
                for path,node in sites(prod):
                    if node.op!='ref' or not path:continue
                    for ref in refs:
                        if ref is not node:
                            where=(i,j)+path
                            yield ('copy',where,ref.args[0].atom),put(a,g,where,ref)

def expand(a,g,cap):
    """Exact-size layers. Compound children refer only to smaller layers."""
    banks={rule.args[0]:[{} for _ in range(cap+1)] for rule in g.args}
    for cost in range(cap+1):
        for rule in g.args:
            key,*productions=rule.args
            for p in productions:
                if p.kind=='atom':
                    if not cost:banks[key][cost][p]=None
                elif p.op=='ref':
                    banks[key][cost].update(banks[p][cost])
                else:
                    # Binary application. Ordered alternatives, no commutativity.
                    l,r=p.args
                    for j in range(cost):
                        for x,y in product(banks[l][j],banks[r][cost-j-1]):
                            banks[key][cost][a.call(p.op,x,y)]=None
    return [t for layer in banks[g.args[-1].args[0]] for t in layer]

def canonical(a,x,y):
    # Universal variables can be renamed. Share evaluation across syntax orders.
    def orient(l,r):
        env={}
        def rewrite(t):
            if t.kind=='atom':
                return env.setdefault(t.atom,'p'+str(len(env)))
            return (t.op,*map(rewrite,t.args))
        return rewrite(l),rewrite(r)
    def key(pair):
        return repr(pair)
    parts=min(orient(x,y),orient(y,x),key=key)
    expr=make(a,('=',*parts))
    names=sorted({t.atom for _,t in sites(expr) if t.kind=='atom'})
    for name in reversed(names):expr=a.call('A',a.atom(name),expr)
    return expr

def walk_space(a,g,allowed,greedy=False):
    # Stop after the supplied budget. Greedy can only expand improving transitions.
    todo=deque([(g,[],None)])
    seen=set()
    while todo:
        curr,history,parent=todo.popleft()
        if curr in seen:continue
        info=yield curr,history,parent
        if greedy and parent is not None and info<=parent:
            continue
        seen.add(curr)
        if len(history)<3:
            for action,nxt in edits(a,curr):
                if action[0] in allowed and nxt not in seen:
                    todo.append((nxt,history+[action],info))

def fit():
    a=Arena()
    c1=load_c1(a)
    g=start(a,c1)
    tables=list(small())
    failures=requests(c1,tables)[0]
    oracle=packed(tables)
    cache={}
    per_generator={}
    def measure(curr):
        if curr in per_generator:return per_generator[curr]
        bank=expand(a,curr,2)
        laws={canonical(a,x,y) for x,y in combinations(bank,2)}
        # Deterministic tie order independent of arena identity.
        eligible=[]
        for law in sorted(laws,key=lambda t:repr(raw(t))):
            if law not in cache:
                bits=oracle(law)
                cache[law]=0 if bits&failures else bits.bit_count()
            if cache[law]:
                eligible.append((cache[law],raw(law)))
        best=max((k for k,_ in eligible),default=0)
        ans=dict(terms=len(bank),pairs=len(bank)*(len(bank)-1)//2,distinct=len(laws),
                 coverage=best,remaining=len(tables)-failures.bit_count()-best,
                 leaders=[t for k,t in eligible if k==best],lawset=laws)
        per_generator[curr]=ans
        return ans
    out={}
    for label,options,greedy in [('fixed',[],False),('names',['fresh'],False),
                                ('references',['copy'],False),('strict',['copy','fresh'],True),
                                ('breadth',['copy','fresh'],False)]:
        gen=walk_space(a,g,options,greedy)
        curr,hist,parent=next(gen)
        trace=[]
        winner=None
        seen_laws=set()
        while True:
            m=measure(curr)
            seen_laws.update(m['lawset'])
            admitted=not greedy or parent is None or m['coverage']>parent
            row=dict(program=raw(curr),edits=hist,admitted=admitted,
                     **{k:v for k,v in m.items() if k!='lawset'})
            trace.append(row)
            score=(m['coverage'],-len(hist),-m['terms'])
            if admitted and (winner is None or score>winner[0]):
                winner=(score,curr,row)
            try:
                curr,hist,parent=gen.send(m['coverage'])
            except StopIteration:break
        best=winner[2]
        out[label]=dict(winner=best,trace=trace,evaluations=len(seen_laws))
        print(label,len(trace),len(seen_laws),best['coverage'],best['edits'],best['leaders'][:1],flush=True)
    print('unique generators',len(per_generator),'unique equations',len(cache))
    save('edit_trace.json',out)
    save('edited_generator.json',a.pack(winner[1]))

if __name__=='__main__':
    fit()
