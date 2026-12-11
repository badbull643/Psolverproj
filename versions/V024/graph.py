import itertools as it,json,time
from pathlib import Path
PARTS=[(0,1,2),(0,0,1),(0,1,0),(0,1,1),(0,0,0)]
ARCS=list(it.permutations(range(3),2))
def route(edges,p):
    n=max(p)+1;V=[0]*n
    for _ in range(n-1):
        W=V.copy()
        for u,v,w in edges:W[p[v]]=max(W[p[v]],V[p[u]]+w)
        V=W
    if all(V[p[v]]-V[p[u]]>=w for u,v,w in edges):return {'potential':V}
    # Extract a positive simple cycle with original edge provenance.
    for k in range(1,n+1):
        for cyc in it.permutations(range(n),k):
            if cyc[0]!=min(cyc):continue
            opts=[[e for e in edges if p[e[0]]==a and p[e[1]]==b] for a,b in zip(cyc,cyc[1:]+cyc[:1])]
            if all(opts):
                C=[max(o,key=lambda e:e[2]) for o in opts]
                if sum(e[2] for e in C)>0:return {'cycle':C}
    raise AssertionError('positive cycle missing')
def partition_refine(p,j):
    labels={};return tuple(labels.setdefault((p[i],int(i==j)),len(labels)) for i in range(3))
def direct(edges,p):
    n=max(p)+1;reach=[[i==j for j in range(n)] for i in range(n)]
    for u,v,w in edges:reach[p[u]][p[v]]=True
    for k in range(n):
        for i in range(n):
            for j in range(n):reach[i][j]|=reach[i][k] and reach[k][j]
    return not any(w and reach[p[v]][p[u]] for u,v,w in edges)
def main():
    out=[];primary=baseline=repairtime=0;repairs=[]
    for code in it.product(range(3),repeat=6):
        edges=[(u,v,c-1) for (u,v),c in zip(ARCS,code) if c];ans=[]
        for p in PARTS:
            t=time.perf_counter_ns();r=route(edges,p);primary+=time.perf_counter_ns()-t
            t=time.perf_counter_ns();b=direct(edges,p);baseline+=time.perf_counter_ns()-t
            assert ('potential'in r)==b;ans.append(r)
        if 'potential'in ans[0]:
            for pi,r in enumerate(ans[1:],1):
                if 'cycle' not in r:continue
                t=time.perf_counter_ns();p=PARTS[pi];cycle=r['cycle'];rr=[]
                for j in range(3):
                    imbalance=sum(int(v==j)-int(u==j) for u,v,w in cycle)
                    refined=partition_refine(p,j);ok=direct(edges,refined)
                    assert not ok or imbalance!=0
                    rr.append(dict(feature=j,imbalance=imbalance,partition=refined,repair=ok))
                repairs.append(dict(code=code,partition=pi,refinements=rr));repairtime+=time.perf_counter_ns()-t
        out.append(dict(code=code,certificates=ans))
    result=dict(graphs=out,repairs=repairs,timing_ms=dict(route=primary/1e6,direct=baseline/1e6,refinement=repairtime/1e6))
    Path('graph_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print('graphs',len(out),'full true',sum('potential'in z['certificates'][0] for z in out),'profiles',len(out)*5,'feasible per partition',[sum('potential'in z['certificates'][i] for z in out) for i in range(5)])
    print('false obstructions',len(repairs),'feature tests',len(repairs)*3,'nonzero',sum(r['imbalance']!=0 for z in repairs for r in z['refinements']),'successful repair',sum(r['repair'] for z in repairs for r in z['refinements']),'times',result['timing_ms'])
if __name__=='__main__':main()
