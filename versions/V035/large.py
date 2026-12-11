from run import *
def test(G,d,T=()):
    R=[[reduce_row(v,T) for v in A] for A in G]
    if all(1 in A for A in R):return [A.index(1) for A in R]
    if not d:return None
    Q=candidates(R,d)
    if Q is None:Q={v>>1 for A in R for v in A if v>>1}
    for q in sorted(Q):
        z=lift(q,T)
        l=test(G,d-1,add(T,2*z))
        if l is None:continue
        h=test(G,d-1,add(T,2*z+1))
        if h is not None:return dict(q=z,zero=l,one=h)
    return None
out={}
for s,(n,G) in json.load(open('inputs.json')).items():
    if n<128:continue
    t=clock();Q=candidates(G,4);tree=test(G,4)
    out[s]=[len(Q),tree,clock()-t]
    print(s,len(Q),bool(tree),out[s][-1])
json.dump(out,open('large.json','w'))
