from time import perf_counter_ns as clock
from pathlib import Path
from collections import Counter
import hashlib,json,csv,sys,platform
from population import cases,digest
from learn import pairs,catalogue,decide,canon,quotient
from syntax import forward
from build import solve
import verify
from itertools import combinations
def write(name,x):
    Path(name+'.json').write_text(json.dumps(x,separators=(',',':'),sort_keys=True)+'\n')
def tab(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def trial(n,P,X,cat,space,L,seeds,mode,conflict):
    history=[];trace=[];teacher=verifytime=0
    def ask(i,j):
        nonlocal teacher
        t=clock();s=L[i]!=L[j]
        if conflict and len(history)==1:s=not s
        teacher+=clock()-t
        history.append((i,j,s))
    start=clock()
    for i,j in seeds:ask(i,j)
    frozen=None
    while True:
        r=decide(mode,n,X,P,cat,history)
        trace.append(r)
        if len(history)==12 or r['state']!='ask' or len(history)==64:
            t=clock();verify.decision(n,space,history,r,mode=='plain');verifytime+=clock()-t
            if frozen is None:frozen=r
        if r['state']!='ask' or len(history)==64:break
        ask(*r['pair'])
    total=clock()-start
    return history,trace,frozen,r,[total-verifytime-teacher,teacher,verifytime]
def confirm(L,H):
    # Number of additional labels needed under no grammar promise, if previous answers truthful.
    n=len(L);same=[(i,j,s) for i,j,s in H if not s]
    _,Z=verify.strict(n,same)
    N={frozenset((L[i],L[j])) for i,j,s in H if s}
    k=len(set(L))
    return len(set(Z))-k+k*(k-1)//2-len(N)
def minimum(X,L):
    H=[(i,j,False) for i,j in enumerate(verify.labels(L))]
    R,_,B=quotient(X,H)
    assert canon(R)==canon(L)
    return len(B)+len({x^y for x,y in combinations(R,2) if x!=y})
def main():
    assert __debug__
    for f in ('PLAN.sha256','FREEZE.sha256'):
        for line in Path(f).read_text().splitlines():
            h,s=line.split('  ');assert hashlib.sha256(Path(s).read_bytes()).hexdigest()==h
    start=clock();pop=list(cases());tm=dict(generation=clock()-start,host=platform.platform(),python=sys.version,present={},learning=[],building=[])
    assert digest(pop)==Path('INPUTS.sha256').read_text().strip()
    write('inputs',pop)
    records=[];builds=[];raw={};obj={};setups=[]
    Q=['plain','first','bucket','failure','balanced']
    K=['generic','basis','saturate','repair','reuse']
    for s in pop:
        seed,f,d,A,b=[s[q] for q in ('seed','f','d','A','b')]
        n=len(b);t=clock();P=pairs(n);t1=clock();cols,X,m=forward(A,b);t2=clock()
        cat=catalogue(X,P);t3=clock();space=verify.data(A,b);t4=clock()
        assert len(cols)==d and len(space)==1<<d
        tm['present'][seed]=[t1-t,t2-t1,t3-t2,t4-t3]
        setups.append(dict(seed=seed,domain=f,d=d,n=n,pairs=len(P),moves=m,words=' '.join(''.join(map(str,w)) or 'id' for w,_ in cols),distinct=len(cat[0]),subspaces=cat[3],partitions=len(cat[1]),attempts=cat[4],draws=s['tries']))
        print(seed,len(cat[1]),flush=True)
        for num,task in enumerate(s['tasks']):
            k,L=task['k'],task['labels'];ok=type(k)==int;case=str(seed)+'_'+str(k);raw[case]={};obj[case]={}
            floor=minimum(X,L) if ok else None
            common=dict(case=case,domain=f,d=d,n=n,k=k,on=int(ok))
            off=(seed+num)%5
            for arm in Q[off:]+Q[:off]:
                H,tr,mid,last,times=trial(n,P,X if arm!='plain' else None,cat if arm=='balanced' else None,space,L,task['seeds'],arm,k=='conflict')
                raw[case][arm]=dict(answers=H,steps=tr)
                exact=last['state']=='unique' and canon(last['answer'])==canon(L)
                if ok:assert (last['state']=='ask' and arm=='plain') or (exact and len(H)>=floor)
                if k=='conflict':assert last['state']=='conflict'
                records.append(dict(common,arm=arm,at12=mid['state'],early=int(exact and len(H)<=12),final=last['state'],exact=int(exact),calls=len(H),minimum=floor,over=len(H)-floor if ok and exact else None,strict_more=confirm(L,H) if ok else None))
                tm['learning'].append(times)
            if k in ('conflict','silent'):continue
            t=clock();opt=verify.depth(A,b,L);tm.setdefault('depth',[]).append(clock()-t)
            assert (opt is not None)==ok
            for arm in K[off:]+K[:off]:
                t=clock();r=solve(A,b,L,arm,cols if arm=='reuse' else None);t1=clock()
                verify.construction(A,b,L,r);t2=clock()
                C=Counter(r['cost']);obj[case][arm]=r
                used={j for x in r['tuple'] or [] for j in range(len(r['words'])) if x>>j&1}
                dep=max([len(r['words'][i]) for i in used],default=0)
                if r['status']=='solved':assert ok and dep>=opt
                if arm=='repair' and ok and r['status']=='solved':assert dep==opt
                forward_moves=C['moves'] if arm!='repair' else C['reconstruct']
                entries=n*forward_moves+C['push_entries']
                builds.append(dict(common,arm=arm,status=r['status'],opt=opt,depth=dep if ok else None,observations=len(r['words']),outputs=len(r['tuple'] or []),steps=C['moves']+C['reconstruct'],entries=entries,checks=C['checks'],dual=C['dual_tests'],xors=C['row_xor']))
                tm['building'].append([t1-t,t2-t1])
    tab('learn',records);tab('construct',builds);tab('setup',setups);write('questions',raw);write('expressions',obj)
    tm['total']=clock()-start;write('times',tm)
if __name__=='__main__':main()
