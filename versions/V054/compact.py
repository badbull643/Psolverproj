"""Compile arbitrary shared-witness tests as systems of homogeneous equations."""
from study import *
def reduce_rows(eq):
    B={}
    for z in eq:
        while z:
            j=z.bit_length()-1
            if j not in B:B[j]=z;break
            z^=B[j]
    for j in sorted(B):
        for k in B:
            if k>j and B[k]>>j&1:B[k]^=B[j]
    return tuple(B[j] for j in sorted(B))
def predecessor(spec,P,d):
    full=[a^(b<<d) for a,b in spec]+[v<<d for v in P]
    return tuple(z for z in reduce_rows(full) if z<1<<d)
def holds(P,x):return all((x&v).bit_count()%2==0 for v in P)
def execute(spec,d,steps):
    rows=[()]
    for op,a,b,_ in steps:
        rows.append(reduce_rows(rows[a]+rows[b]) if op=='&' else predecessor(spec['AB'.index(op)],rows[a],d))
    return rows
def compact_search(spec,d,x,y):
    # Generic cost-order semantic closure, no formula or factoring supplied.
    known={():['T',0]};levels=[[()]];attempts=0
    for k in range(1,8):
        new=[]
        def candidates():
            for p in levels[k-1]:
                for a in range(2):
                    yield predecessor(spec[a],p,d),'AB'[a]+known[p][0]
            for j in range(1,k):
                for p in levels[j]:
                    for q in levels[k-1-j]:
                        if p<q:yield reduce_rows(p+q),'('+known[p][0]+' & '+known[q][0]+')'
        for p,t in candidates():
            attempts+=1
            if p not in known:
                known[p]=[t,k];new.append(p)
                if holds(p,x)!=holds(p,y):return [t,k,p,attempts,len(known)]
        levels.append(new)
    raise AssertionError('cap')
def main():
    R=json.load(open('test.json'))
    t=clock();n=0
    for r in R:
        if r['family']!='linear':continue
        for z in r['results'].values():
            for P,rec in zip(execute(r['spec'],3,z['steps'])[1:],z['steps'],strict=True):
                assert rec[3]==sum(1<<x for x in range(8) if holds(P,x))
                n+=1
    tm=clock()-t
    r=next(r for r in R if r['family']=='linear' and r['index']==10)
    cases=[]
    for m in [1,10,30]:
        spec=[[(x<<(3*j),y<<(3*j)) for j in range(m) for x,y in eq] for eq in r['spec']]
        t=clock();proof=compact_search(spec,3*m,0,6);elapsed=clock()-t
        print(m*3,proof[:2],len(proof[2]),proof[3:])
        assert proof[1]==4
        cases.append([3*m,proof,elapsed])
    print('checked',n)
    save('compact.json',[[d,p] for d,p,_ in cases]);save('compact_ns.json',[tm]+[v for d,p,v in cases])
if __name__=='__main__':main()
