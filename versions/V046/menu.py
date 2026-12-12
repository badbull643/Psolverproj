from profiles import *
def pareto(S):
 return tuple(sorted(a for a in S if not any(b!=a and all(x<=y for x,y in zip(b,a)) for b in S)))
@cache
def menu(g,w):
 if len(set(g))==1:return (tuple(0 if g[0]==i else -1 for i in range(3)),)
 return pareto({tuple(max(l,r)+c if max(l,r)>=0 else -1 for l,r in zip(L,R)) for c,a,b,u in moves(g,w) for L in menu(a,u) for R in menu(b,u)})
@cache
def sig(g,w):
 return (tuple(sorted(set(g))),info(g,w)[2:5],menu(g,w))
if __name__=='__main__':
 for d in [6,7]:
    p,h,v,w,g,Z=json.load(open('witness%d.json'%d));g=bytes(g);w=tuple(w)
    print(d,sig(g,w))
    for j in range(4):
        print(j,[sig(a,w[1:]) for a in split(g,j)])
    print(Z[1][1][0],Z[1][1][1][0],Z[1][1][2][0])
@cache
def finish(S,h,v):
 labels,prices,M=S
 rows={i:bytes(x>>i&1 for x in h) for i in labels}
 classes=sorted(set(rows.values()))
 costs={r:raw(r,v) for r in classes}
 if len(classes)==1:return costs[classes[0]]
 if len(classes)==2:
    j=next(i for i in labels if list(rows.values()).count(rows[i])==1)
    return prices[j]+max(costs.values())
 return min(max(a[i]+costs[rows[i]] for i in labels) for a in M)
@cache
def last(S,h,v):
 return min([finish(S,h,v)]+[c+max(last(S,a,u),last(S,b,u)) for c,a,b,u in moves(h,v)])
@cache
def prefix(g,w,h,v,m):
 z=last(sig(g,w),h,v)
 if not m or not w:return z
 return min([z]+[c+max(prefix(a,u,h,v,m-1),prefix(b,u,h,v,m-1)) for c,a,b,u in moves(g,w)])
@cache
def one(g,w,h,v,m):
 return min([prefix(g,w,h,v,m)]+[c+max(one(g,w,a,u,m),one(g,w,b,u,m)) for c,a,b,u in moves(h,v)])
