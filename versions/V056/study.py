"""Construct all branches without looking up a hidden target. Holdouts generated later."""
from engine import *
from pathlib import Path
import sys,statistics
budgets=[4,8,12]
arms=['small','per_edge','canonical','pool','glue','combined']
def tree(arm,cap,L,C,S,extra,X):
    n=len(L);r=Random(560300+100*cap+arm) if type(arm)==int else None
    questions=list(zip(map(len,L),C))
    base=questions+list(zip(map(len,extra),X)) if arm in ('pool','combined') else questions
    nodes=[];work=Counter()
    def rec(V):
        k=V.bit_count()
        if k==1:return -V.bit_length()
        work['ordinary_scores']+=len(base)
        choices=[];anchor=None;top=0
        for j,(e,A) in enumerate(base):
            U=A&V;p=U.bit_count()
            if not 0<p<k:continue
            gain=p*(k-p)
            if j<n and top<p<=k//2:anchor=j;top=p
            if arm=='per_edge':gain=gain/e
            if arm=='small':gain=0
            choices.append((-gain,e,j,U))
        assert choices
        best,price,j,Y=r.choice(choices) if r else min(choices)
        query=[j]
        if arm in ('glue','combined') and top and -best<(k//2)*(k-k//2):
            work['anchor_steps']+=1;work['glue_scores']+=n
            scores=[0]*n
            for z in bits(V):
                work['split_terms']+=len(S[z])
                for p in bits(answer_union(S,anchor,z)):scores[p]+=1
            idx=None
            for p,h in enumerate(scores):
                cost=-h*(k-h)
                if cost>best:continue
                e=size(L[anchor],L[p])
                if (cost,e)<(best,price):idx=p;best=cost;price=e
            if idx!=None:
                Y=sum(1<<z for z in bits(V) if answer_union(S,anchor,z)>>idx&1)
                query=[anchor,idx];work['synthesized']+=1
        assert 0<Y<V and (Y&V)==Y
        pos=len(nodes);nodes.append(None)
        nodes[pos]=[query,price,rec(Y),rec(V^Y)]
        return pos
    assert rec((1<<n)-1)==0 and len(nodes)==n-1
    return nodes,work
def query_graph(node,L,extra):
    q=node[0]
    if len(q)==2:return glue(L[q[0]],L[q[1]])
    return L[q[0]] if q[0]<len(L) else extra[q[0]-len(L)]
def report(nodes,n,H):
    rows={b:Counter() for b in budgets}
    lengths=[None]*n;totaljoins=0
    def visit(i,d,e,joins):
        nonlocal totaljoins
        if i<0:
            V=1<<(-1-i)
            lengths[-1-i]=[d,e];totaljoins+=joins
        else:
            q,price,y,no=nodes[i]
            V=visit(y,d+1,e+price,joins+(len(q)>1))|visit(no,d+1,e+price,joins+(len(q)>1))
        for b in budgets:
            if d==b or (d<b and i<0):
                k=V.bit_count();c=rows[b];c['identified']+=int(k==1)
                c['sum_remaining']+=k*k
                if k>1:
                    for f,examples in H.items():
                        err=amb=0
                        for ans in examples:
                            h=(V&ans).bit_count()
                            err+=min(h,k-h);amb+=k*int(0<h<k)
                        c['errors_'+f]+=err;c['ambiguous_'+f]+=amb
        return V
    assert visit(0,0,0,0)==(1<<n)-1
    assert all(lengths)
    return dict(times=lengths,joins=totaljoins,budget=rows)
def experiment(cap):
    whole=now();T={}
    def timed(key,fn,*args):
        t=now();v=fn(*args);T[key]=now()-t
        return v
    syntax,index,L,C=timed('classes',classes,cap)
    n=len(L);print('cap syntax semantics',cap,len(syntax),n,flush=True)
    S=timed('splits',compile_glue,syntax,index,L,C)
    r=Random(560100+cap)
    extra=timed('pool_generation',lambda:[random_graph(r,cap) for i in L])
    X=timed('pool_scores',lambda:[truth(L,E) for E in extra])
    cases={}
    for a in arms+list(range(16)):
        tag=a if type(a)==str else 'random'+str(a)
        nodes,work=timed(tag,tree,a,cap,L,C,S,extra,X)
        cases[tag]=dict(nodes=nodes,work=work)
        if type(a)==str:print(tag,work,flush=True)
    # No test examples or test labels are available above this line.
    counts,graphs=timed('holdout_generate',holdouts,cap)
    H=timed('holdout_labels',lambda:{f:[truth(L,E) for E in graphs[i*32:i*32+32]] for i,f in enumerate(counts)})
    start=now()
    for case in cases.values():case.update(report(case['nodes'],n,H))
    T['metrics']=now()-start
    prefix='main' if cap==4 else 'dev'
    save(prefix+'.json',dict(cap=cap,index=index,reps=L,canonical=C,extra=extra,extra_scores=X,holdouts=graphs,
                             draws=counts,holdout_scores=H,cases=cases))
    T['total']=now()-whole;save(prefix+'_ns.json',T)
if __name__=='__main__':
    if not __debug__:raise ValueError('Assertions required')
    experiment(int(sys.argv[1]))
