from study import *
def minimum(n):
    return n*((n-1).bit_length()+1)-(1<<(n-1).bit_length())
def optimum(rows,n,limit=6000):
    Z=[(m,len(g)) for m,g in rows]
    count=Counter()
    @lru_cache(None)
    def choose(V):
        k=V.bit_count()
        if k==1:return -V.bit_length()
        count['states']+=1
        if count['states']>limit:raise OverflowError
        h=(k-1).bit_length()
        lo,hi=((1<<(h-2)),(1<<(h-1))) if k>2 else (1,1)
        low=max(lo,k-hi);high=k-low
        orders={}
        for j,(m,cost) in enumerate(Z):
            x=V&m;a=x.bit_count()
            if a<low or a>high:continue
            key=min(x,V^x)
            if key in orders and orders[key][1]<=cost:continue
            orders[key]=(abs(2*a-k),cost,j,x)
        for diff,e,j,x in sorted(orders.values()):
            y=choose(x)
            if y is None:continue
            no=choose(V^x)
            if no is not None:return (j,y,no)
        count['fail']+=1
        return None
    try:T=choose((1<<n)-1)
    except OverflowError:return 'limit',count
    return T,count
def flatten(T,rows):
    out=[]
    def emit(t):
        if type(t)==int:return t
        j,y,no=t;k=len(out);out.append(None)
        out[k]=[rows[j][1],emit(y),emit(no)]
        return k
    assert emit(T)==0
    return out
def assess(tree,L):
    N=len(L);costs=[];counts=Counter()
    def visit(k,V,d,e):
        if k<0:
            assert V==1<<(-k-1)
            costs.append([d,e]);return
        g,y,no=tree[k];G=tuple(map(tuple,g));counts[len(g)]+=1
        H=truth(L,G)
        assert H&V and H&V!=V
        visit(y,V&H,d+1,e+len(g));visit(no,V&~H,d+1,e+len(g))
    visit(0,(1<<N)-1,0,0)
    assert len(costs)==N
    a,b=zip(*costs)
    return [sum(a),max(a),sum(b),max(b),dict(counts)]
def mixed(q,L):
    return list(zip(q['canonical'],L))+list(zip(q['extra_scores'],q['extra']))
def main():
    start=now()
    q=load('main.json');L=[tuple(map(tuple,t)) for t in q['reps']]
    n=len(L)
    f=load('five.json')
    Y=mixed(q,L)
    r=Random(560501)
    extra=[random_graph(r,6) for _ in range(5000)]
    Z=f+[(truth(L,g),g) for g in extra if len(g)==6]
    records={}
    for tag,rows in [('pool',Y),('five',f),('six',Z),('eight',Z+Y)]:
        t=now()
        R,c=optimum(rows,n,2500)
        records[tag]=now()-t
        print(tag,len(rows),c,flush=True)
        if type(R)==tuple:
            tree=flatten(R,rows)
            a=assess(tree,L)
            assert a[0]==minimum(n)
            save('optimal_'+tag+'.json',tree)
            print('achieved',a,flush=True)
    records['total']=now()-start;save('opt_ns.json',records)
if __name__=='__main__':main()
