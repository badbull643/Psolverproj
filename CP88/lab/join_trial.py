"""Follow-up controls after seeing the full scoring cost."""
from compare_b import *
from comparison_trial import chain
from probe import problem
from blind import search_panel
from pathlib import Path
from itertools import islice
from copy import deepcopy
import json

def full_first(n):
    # Try one bracketing across orders before other bracketings.
    for size in range(n,1,-1):
        for shape in trees(tuple(range(size))):
            def permute(t):
                return order[t] if type(t)==int else tuple(map(permute,t))
            for order in permutations(range(n),size):
                yield permute(shape)

def prioritize(a,report,p,stats):
    # Match two arbitrary relation applications to the common B template.
    # Retain one representative per interface and resource set in this pass.
    # Original stream remains available if verification fails.
    shape=a.value(report.args[2])
    left,right=shape[2][1:]
    goal=encode(make(a,p['goal']))
    def bind(form,x,env):
        stats['visits']+=1
        if form[0]=='hole':
            return env.setdefault(form[1],x)==x
        return form[0]==x[0] and all(bind(v,w,env) for v,w in zip(form[1:],x[1:],strict=True))
    pool=[(1<<i,encode(make(a,s)),i) for i,s in enumerate(p['facts'])]
    seen={(mask,t) for mask,t,_ in pool}
    sent=set()
    k=0
    while k<len(pool):
        for j in range(k):
            for i1,i2 in ((j,k),(k,j)):
                m,x,t=pool[i1]
                n,y,u=pool[i2]
                stats['pairs']+=1
                if m&n:
                    continue
                env={}
                if not (bind(left,x,env) and bind(right,y,env)):
                    continue
                value=fill(shape[3],env)
                tree=(t,u)
                if value==goal:
                    sent.add(tree)
                    yield tree
                key=(m|n,value)
                if key not in seen:
                    seen.add(key)
                    pool.append((m|n,value,tree))
        k+=1
    for tree in full_first(len(p['facts'])):
        if tree not in sent:
            yield tree

def evaluate(a,p,report,program,mode,cap=32):
    stats=dict(checks=0,pairs=0,visits=0,proof=None)
    n=len(p['facts'])
    gen=prioritize(a,report,p,stats) if mode=='join' else full_first(n)
    ws=[]
    accept,_,record=checker(p,([program[0]],(),ws))
    for tree in islice(gen,cap):
        path,w=inline(program,tree,n)
        item=(0,path,len(ws))
        ws.append(w)
        stats['checks']+=1
        if accept(item):
            cert=record(item)
            verify(p,cert)
            stats.update(proof=cert,witness=w,tree=tree)
            break
    return stats

def relocate(a,old,new,program):
    # Re-find an unchanged selected subtree without assuming either orientation.
    from primitive import at
    out=deepcopy(program)
    j,code=out[0]
    ref=make(a,at(old['laws'][j],code[0]))
    from lab import sites
    for path,obj in sites(make(a,new['laws'][j])):
        if ref is obj:
            code[0]=list(path)
            return out
    return None

def main():
    a=Arena()
    root=Path(__file__).parent
    source=(root/'comparison.jsonl').read_text().splitlines()
    training=json.loads(source[0])
    report=a.unpack(training['report'])
    original=training['training'][0]
    prog=search_panel(original)['program']
    rows=[]
    for n in range(2,6):
        records=[]
        for order in permutations(range(n)):
            p=chain(n)
            p['facts']=[p['facts'][i] for i in order]
            r=dict(n=n,order=order,input=p)
            for mode in ['full','join']:
                r[mode]=evaluate(a,p,report,prog,mode)
            require(r['join']['proof'] is not None)
            rows.append(r)
            records.append(r)
        for mode in ['full','join']:
            panel=[r[mode] for r in records]
            print(n,mode,len(panel),sum(z['proof'] is not None for z in panel),
                  *(sum(z[k] for z in panel) for k in ('checks','pairs','visits')))
    for line in source[1:]:
        r=json.loads(line)
        if 'label' not in r:
            continue
        p=r['input']
        label=r['label']
        result=evaluate(a,p,report,prog,'join')
        require(bool(result['proof'])==bool(r['result']['proof']))
        if label=='reverse definition':
            moved=relocate(a,original,p,prog)
            repaired=evaluate(a,p,report,moved,'join')
            require(repaired['proof'] is not None)
            rows.append(dict(label='relocated',input=p,result=repaired))
        rows.append(dict(label=label,input=p,result=result))
    # Longer, reversed premise order. No exhaustive enumeration required.
    for n in (6,8,10):
        p=chain(n)
        p['facts'].reverse()
        result=evaluate(a,p,report,prog,'join')
        require(result['proof'] is not None)
        print('long',n,result['checks'],result['pairs'],result['visits'])
        rows.append(dict(label='long',input=p,result=result))
    path=root/'join.jsonl'
    data=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows)
    if path.exists():
        require(path.read_text()==data)
    else:
        path.write_text(data)
if __name__=='__main__':
    main()
