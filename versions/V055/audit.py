from study import *
import csv,statistics
def all_values(Q,M):
    for rest in it.product(range(len(M[0])),repeat=nv(Q)-1):
        v=(0,)+rest
        if all((M[a][v[i]]>>v[j])&1 for i,a,j in Q):yield v
def audit_answer(Q,M):
    return [[*v] for v in all_values(Q,M)]
def image(Q):
    nodes=sorted({0}|{j for i,a,j in Q});pos={u:i for i,u in enumerate(nodes)}
    return [(pos[i],a,pos[j]) for i,a,j in Q]
def check_unbounded(r):
    U=r['U'];M=r['M'];p=U['states'];E=U['edges']
    assert len(p)==len(set(map(tuple,p))) and p[0]==[0,0]
    must=set()
    for i,(x,y) in enumerate(p):
        for a in (0,1):
            for u,v in it.product(range(len(M[0][0])),repeat=2):
                if M[0][a][x]>>u&1 and M[1][a][y]>>v&1:must.add((i,a,p.index([u,v])))
    assert must==set(map(tuple,E))
    for D,h in zip(M[2:],U['hom']):
        if h!=None:
            assert h[0]==0 and all(D[a][h[x]]>>h[y]&1 for x,a,y in E)
        # Scalar greatest simulation by sets of pairs
        Z=set(it.product(range(len(p)),range(len(D[0]))))
        while True:
            T={(x,u) for x,u in Z if all(any((y,v) in Z for v in bits(D[a][u])) for i,a,y in E if x==i)}
            if Z==T:break
            Z=T
        yield (0,0) in Z
def forced(Q,M):
    models=[list(all_values(Q,D)) for D in M[:2]]
    assert all(models)
    return [(i,j) for i,j in it.combinations(range(nv(Q)),2)
            if any(all(t[i]==t[j] for t in models[w]) and all(t[i]!=t[j] for t in models[1-w]) for w in [0,1])]
def run():
    X=load('test.json');L=language();assert load('patterns.json')==json.loads(json.dumps(L))
    extra={(f,i):Q for f,i,Q,n in load('extension.json')[0]}
    O=load('orders.json');dev=load('train.json')
    records=[];clock=Counter()
    t=now();checks=0
    for r in X:
        M=r['M'];U=r['U']
        assert list(check_unbounded(r))==[bool(s[0]&1) for s in U['simulation']]
        if r['index']<2:
            for Q in L:
                for D in M:
                    assert (next(all_values(Q,D),None)!=None)==(check(Q,D)!=None)
                    checks+=1
        Q=r['solution'] or extra.get((r['family'],r['index']))
        assert bool(Q)==all(h is None for h in U['hom'])
        if Q:
            for j in (0,1):
                assert all(M[j][a][U['states'][x][j]]>>U['states'][y][j]&1 for x,a,y in Q)
            for D in M[2:]:assert next(all_values(image(Q),D),None)==None
        best=[j for j in r['ok'] if len(L[j])==len(Q)]
        diff={j:forced(L[j],M) for j in best}
        rec=dict(family=r['family'],index=r['index'],kind=r['kind'],opt=len(Q) if Q else None,
            outside_tree=bool(Q and any(v[0]&1 for v in U['simulation'])),count=len(best),
            minvars=min((nv(L[j]) for j in best),default=None),maxvars=max((nv(L[j]) for j in best),default=None),
            switch=any(diff.values()),forced=bool(best and all(diff.values())),
            no_one_join=bool(best and min(len(L[j])+1-nv(L[j]) for j in r['ok'])>1),
            unseen=bool(best and not any(set(d['ok'])&set(r['ok']) for d in dev)))
        records.append(rec)
    clock['audit']=now()-t
    print('sample truth checks',checks)
    with open('patterns_by_task.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    for f in families+['all']:
        B=[r for r in records if r['family']==f or f=='all']
        print(f,Counter(x['opt'] for x in B),{k:sum(x[k] for x in B) for k in ['outside_tree','switch','forced','no_one_join','unseen']},
              'maxvars>minvars',sum(x['minvars']!=x['maxvars'] for x in B),
              'three required',sum(bool(x['minvars'] and x['minvars']>=3) for x in B))
    print('all distinct',len({str(x['M']) for x in X}),'overlap individual tables',len({str(m) for x in X for m in x['M']}&{str(m) for x in dev for m in x['M']}))
    print('joint proof',L[X[67]['ok'][0]],forced(L[X[67]['ok'][0]],X[67]['M']))
    with open('scores.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['family','order','cap','fits','shortest'])
        for fam in families+['all']:
            for k in ['short','pooled','typed','random']:
                for b in [16,64,256]:
                    hit=best=0
                    for r in X:
                        if fam!='all' and r['family']!=fam:continue
                        for v in (r['random'] if k=='random' else [r['first'][k]]):
                            if v and v[0]<=b:
                                hit+=1
                                best+=len(L[v[1]])==len(r['solution'])
                    D=32 if k=='random' else 1
                    w.writerow([fam,k,b,hit/D,best/D])
                    if fam=='all':print(k,b,hit/D,best/D)
    for k in ['short','pooled','typed']:
        samples=[]
        for j in range(6):
            t=now();count=0
            for r in X:
                seq=range(len(L)) if k=='short' else O[kind(r['M']) if k=='typed' else k]['order']
                win=None
                for ix,i in enumerate(seq[:64],1):
                    count+=1
                    if fits(L[i],r['M']):win=[ix,i];break
                exp=r['first'][k]
                assert win==(exp if exp and exp[0]<=64 else None)
            if j:samples.append(now()-t)
        print('checks at 64',k,count);clock[k]=samples
    save('audit_ns.json',clock)
if __name__=='__main__':run()
