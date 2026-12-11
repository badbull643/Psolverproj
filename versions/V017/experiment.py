"""Finite semantic dictionaries: exact recursively discharged obligations.
No external deps. All implications of arity <=2 except trivial/ redundant binary.
"""
import itertools as it, json, time, pathlib
P=pathlib.Path(__file__).parent

def combos(n): return it.combinations(range(n),2)

def make(name, m, domain, mode, false=False, variant=''):
    worlds=list(it.product(domain,repeat=m)); full=(1<<len(worlds))-1
    names=[]; masks=[]; lookup={}
    def add(label, pred):
        # Pack bits from a byte vector to avoid quadratic large-int updates.
        b=bytearray((len(worlds)+7)//8)
        for i,w in enumerate(worlds):
            if pred(w): b[i//8]|=1<<(i%8)
        z=int.from_bytes(b,'little')
        if z==full: return None
        if z not in lookup:
            lookup[z]=len(names); names.append(label); masks.append(z)
        return lookup[z]
    if mode=='div':
        rel={(i,j):add(f'x{i}|x{j}',lambda w,i=i,j=j:w[j]%w[i]==0) for i in range(m) for j in range(m) if i!=j}
        src=[rel[i,i+1] for i in range(m-1)]; goal=rel[m-1,0] if false else rel[0,m-1]
    elif mode=='eq':
        rel={(i,j):add(f'x{i}=x{j}',lambda w,i=i,j=j:w[i]==w[j]) for i,j in combos(m)}
        src=[rel[i,i+1] for i in range(m-1)]
        if m>=4 and not false: src.append(rel[0,m-1]); goal=rel[0,2]
        else: goal=rel[0,m-1]
        if false:src=src[:-1]
    elif mode=='mod':
        rel={(i,j,d):add(f'x{j}-x{i}={d} mod 3',lambda w,i=i,j=j,d=d:(w[j]-w[i])%3==d) for i,j in combos(m) for d in range(3)}
        src=[rel[i,i+1,1] for i in range(m-1)]; goal=rel[0,m-1,(m-1+int(false))%3]
    else:
        ed=list(combos(m)); src=[add(f'x{i}!=x{j}',lambda w,i=i,j=j:w[i]!=w[j]) for i,j in ed]
        goal=add('false',lambda w:False)
        if variant=='subset':
            sets=set(it.combinations(ed,2))
            for es in (ed,ed[::-1]):
                for k in range(3,len(ed)+1):sets.add(tuple(sorted(es[:k])))
            for k in range(3,m+1):
                for s in it.combinations(range(m),k):sets.add(tuple(it.combinations(s,2)))
            for es in sorted(sets,key=lambda x:(len(x),x)):
                add(' & '.join(f'x{i}!=x{j}' for i,j in es),lambda w,es=es:all(w[i]!=w[j] for i,j in es))
    src=list(dict.fromkeys(src)); assert None not in src and goal is not None and goal not in src
    assert len(worlds)<=4096 and len(names)<=100
    return dict(name=name,worlds=len(worlds),names=names,masks=masks,src=src,goal=goal)

def cases():
    for m in range(3,7):yield make(f'div{m}',m,[1,2,3,6],'div')
    for m in range(3,7):yield make(f'eq{m}',m,[0,1],'eq')
    for m in range(3,6):yield make(f'mod{m}',m,[0,1,2],'mod')
    for n in range(2,5):
        for v in ['pair','subset']:yield make(f'php{n}-{v}',n+1,range(n),'php',variant=v)
    yield make('div-reverse',4,[1,2,3,6],'div',True)
    yield make('mod-wrong',4,[0,1,2],'mod',True)
    yield make('eq-missing',4,[0,1],'eq',True)

def rules_for(masks):
    n=len(masks); unary=[set() for _ in masks]; rules=[]; checks=0
    for i,x in enumerate(masks):
        for h,z in enumerate(masks):
            if i==h:continue
            checks+=1
            if x&~z==0:unary[i].add(h);rules.append((i,i,h))
    for i,j in combos(n):
        z=masks[i]&masks[j]; ignore=unary[i]|unary[j]|{i,j}
        for h,y in enumerate(masks):
            if h in ignore:continue
            checks+=1
            if z&~y==0:rules.append((i,j,h))
    return rules,checks

def closure(rules,src):
    have=set(src); proof={}; rounds=0
    while True:
        change=False; rounds+=1
        for a,b,h in rules:
            if a in have and b in have and h not in have:
                have.add(h);proof[h]=[a,b];change=True
        if not change:return have,proof,rounds

def batch(rules,n,scenarios):
    N=len(scenarios); universe=(1<<N)-1; have=[0]*n; blocked=[0]*n
    for i,(src,ban) in enumerate(scenarios):
        for a in src:have[a]|=1<<i
        for a in ban:blocked[a]|=1<<i
    rounds=0; checks=0
    while True:
        change=False;rounds+=1
        for a,b,h in rules:
            checks+=1
            new=have[a]&have[b]&~blocked[h]&~have[h]
            if new:have[h]|=new;change=True
        if not change:break
    return have,rounds,checks

def minimal_masks(xs):
    ans=[]
    for x in sorted(xs,key=lambda x:(x.bit_count(),x)):
        if not any(y&x==y for y in ans):ans.append(x)
    return ans

def run(c):
    t=time.perf_counter(); masks=c['masks']; n=len(masks); src=c['src']; g=c['goal']; full=(1<<c['worlds'])-1
    rules,checks=rules_for(masks); t_rules=time.perf_counter()-t
    t=time.perf_counter(); reach,proof,rounds=closure(rules,src); t_proof=time.perf_counter()-t
    cand=sorted(reach-set(src)); subsets=1<<len(src)
    ss=[([a for k,a in enumerate(src) if i>>k&1],[]) for i in range(subsets)]
    bans=[(a,) for a in cand]+list(it.combinations(cand,2))
    ss += [(src,list(b)) for b in bans]; assert len(ss)<=10000
    t=time.perf_counter(); vec,r,bc=batch(rules,n,ss); t_batch=time.perf_counter()-t
    t=time.perf_counter(); sem=[]; synt=[]; obligations={}; bad_obligations={}; semgap=0
    # Semantic necessity witnesses: each bad world contributes the premises false there.
    for h in range(n):
        semantic=[]; syntactic=[]
        for i,(s,_) in enumerate(ss[:subsets]):
            val=full
            for a in s:val &= masks[a]
            ok=val&~masks[h]==0
            if ok:semantic.append(i)
            if vec[h]>>i&1:
                assert ok;syntactic.append(i)
            elif ok:semgap+=1
        sem.append(minimal_masks(semantic));synt.append(minimal_masks(syntactic))
        if h not in reach:continue
        singles=[];pairs=[]
        for j,ban in enumerate(bans):
            if h in ban:continue # do not count prohibition of goal itself
            if not (vec[h]>>(subsets+j)&1):
                if len(ban)==1:singles.append(ban[0])
                elif not any(x in singles for x in ban):pairs.append(list(ban))
        obligations[str(h)]={'single':singles,'pair':pairs}
        # exact semantic obligation hypergraph on source indices, with witness world index
        edges={}
        bad=full&~masks[h]
        while bad:
            bit=bad&-bad;bad^=bit
            edge=sum(1<<k for k,a in enumerate(src) if not masks[a]&bit)
            edges.setdefault(edge,bit.bit_length()-1)
        bad_obligations[str(h)]={str(x):edges[x] for x in minimal_masks(edges)}
    t_ob=time.perf_counter()-t
    return {**c,'rules':rules,'rules_checks':checks,'reachable':sorted(reach),'proof':proof,'rounds':rounds,'scenarios':ss,'vector':vec,'semantic_supports':sem,'rule_supports':synt,'obligations':obligations,'semantic_obligations':bad_obligations,'semantic_gap_scenarios':semgap,'batch_rounds':r,'batch_rule_checks':bc,'seconds':{'rule_generation':t_rules,'direct_proof_closure':t_proof,'batch_closure':t_batch,'obligation_extract':t_ob}}

if __name__=='__main__':
    out=[]; start=time.perf_counter()
    for c in cases():
        r=run(c);out.append(r);g=r['goal']; o=r['obligations'].get(str(g),{})
        print(c['name'],c['worlds'],len(c['names']),len(r['rules']),len(r['scenarios']),g in r['reachable'],o,flush=True)
    (P/'results.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print('elapsed',time.perf_counter()-start)
