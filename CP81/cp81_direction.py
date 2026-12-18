"""Choose research questions from common structure in a backlog of roots."""
from cp81_experiment import (L,U,O,C,task,Invalid,CAP,FILES,write,digest,random,Counter)


def hypotheses(a,m,roots):
    """Extract a variable-bearing subexpression and ask for its preimage.
    The solver receives only the newly constructed task, never its witness.
    """
    support=Counter()
    parts={}
    for root in roots:
        p=L.Problem(a,m,root)
        local=set()
        for path,node in L.Q.sites(p.expr):
            m.pay('agenda_site')
            if not path or node is p.x:
                continue
            sites=[z for _,z in L.Q.sites(node)]
            m.pay('agenda_measure',len(sites))
            if p.x not in sites:
                continue
            local.add(node)
            parts.setdefault(node,(root,path,len(sites)))
        support.update(local)
    for node,(root,path,size) in parts.items():
        m.pay('agenda_bid')
        if support[node]<2:
            continue
        # Estimated duplication removed by naming a recurrent subtree.
        yield (support[node]-1)*size,root,path,node


def ask(a,m,parent,path):
    p=L.Problem(a,m,parent)
    node=L.Q.at(p.expr,path)
    # Probe with an occurrence from the observed function, offset to break
    # simple copies. No solution of a supplied root is needed.
    x=U.step(m,'add',(p.literals[-1],1))
    y=L.term_value(a,m,node,p.x,x)
    g=parent.args[0]
    h=a.call('term/eq',node,L.Q.const(a,y))
    return C.task(a,L.Q.replace_at(a,g,(2,),h))


def panel(seed):
    rng=random.Random(seed)
    batch=[]
    for block in range(2):
        k,b,h,j=rng.sample(range(13,74),4)
        base=f'({k}*x+{b})'
        for i in range(6):
            x=rng.randint(75,190)
            z=k*x+b
            n=rng.randint(2,47)
            left=f'{n}/{base}'
            right=f'{n}/{z}'
            if i%3:
                left,right=f'{h}+{left}',f'{h}+{right}'
            if i%3==2:
                left,right=f'{j}/({left})',f'{j}/({right})'
            batch.append(('ratio'+str(i%3),left+'=='+right))
    rng.shuffle(batch)
    return batch


def execute(batch,mode):
    m=U.Meter(len(batch)*CAP)
    total=m.cap
    a=O.Arena(m)
    lab=L.Lab(a,m,'full')
    roots=[task(a,s) for _,s in batch]
    remaining=list(range(len(batch)))
    rows=[]
    def attempt(t,**meta):
        m.cap=min(total,m.paid+CAP)
        start=m.paid
        try:
            ans=lab.solve(t)
        except U.Exhausted:
            ans=None
        finally:
            m.cap=total
        rows.append(dict(**meta,paid=m.paid-start,result=ans))
        return ans
    if mode in ('directed','arrival-study'):
        offers=sorted(hypotheses(a,m,roots),key=lambda x:-x[0])
        for bid,parent,path,node in offers:
            question=ask(a,m,parent,path)
            if question in roots:
                continue
            answer=attempt(question,bid=bid,parent=roots.index(parent),path=path,question=a.pack(question))
            if answer and lab.generators:
                break
    try:
        while remaining:
            if mode in ('directed','shortest'):
                # Search smaller residual tasks first. Recompute after each
                # acquisition so known cheap requests can be retired early.
                def cost(i):
                    p=L.Problem(a,m,roots[i])
                    length=sum(1 for _ in L.Q.sites(p.expr))
                    m.pay('agenda_rank',length)
                    for prog in lab.programs:
                        try:
                            v=L.run(m,prog,lab.inputs(p,p.y))
                            if L.E.integer_literal(v) and p.f(v)==p.y:
                                return 0
                        except Invalid:
                            pass
                    return length
                i=min(remaining,key=cost)
            else:
                i=remaining[0]
            remaining.remove(i)
            attempt(roots[i],index=i)
    except U.Exhausted:
        pass
    return dict(rows=rows,events=lab.events,paid=m.paid,ledger=dict(m.count),cap=total)


def freeze():
    hashes={p:digest(p) for p in FILES+['cp81_direction.py']}
    seed=int(hashes['cp81_direction.py'][:12],16)
    return dict(hashes=hashes,batches=[panel(seed+i) for i in range(2)],
                modes=['directed','shortest','arrival-study','arrival'])


if __name__=='__main__':
    f=freeze()
    write('cp81_direction_freeze.json',f)
    data=[]
    for batch in f['batches']:
        d={}
        for mode in f['modes']:
            z=d[mode]=execute(batch,mode)
            print(mode,z['paid'],sum(1 for r in z['rows'] if 'index' in r and r['result']),
                  [(r.get('index','study'),r['paid']) for r in z['rows']],flush=True)
        data.append(d)
    write('cp81_direction_results.json',data)
