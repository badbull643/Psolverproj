from engine import solve
from verify import check
from time import perf_counter_ns as now
from pathlib import Path
import json,math
arms=['first','mrv','parts','parity','three','lift','both','wait','each']
fields='items choices incidences min_item max_item min_size max_size sizes mean_item mean_size'.split()
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def read(p):return json.loads(Path(p).read_text())
def features(n,A):
    d=[0]*n;f=[]
    for x in A:
        f.append(x.bit_count())
        while x:
            b=x&-x;d[b.bit_length()-1]+=1;x-=b
    z=sum(d)
    return [n,len(A),z,min(d),max(d),min(f,default=0),max(f,default=0),len(set(f)),z/n,z/max(1,len(A))]
def run(n,A,arm):
    proof,c,elapsed=solve(n,A,arm)
    t=now();bill=check(n,A,proof) if proof[0]!='cap' else 0
    vt=now()-t
    cost=max(c['search']+bill,10000000 if proof[0]=='cap' else 0)
    entry=dict(cost=cost,c=c,bill=bill,answer=proof[0],size=len(json.dumps(proof,separators=(',',':'))))
    return entry,proof,[elapsed,vt]
def learn(X,Y):
    counters=[0,0]
    def leaf(I):
        counters[0]+=1
        v,j=min((sum(math.log(Y[i][m]['cost']) for i in I),j) for j,m in enumerate(arms) if j)
        return v,arms[j]
    def tree(I,h):
        opt=leaf(I)
        if not h or len(I)<12:return opt
        for j in range(len(fields)):
            for t in sorted({X[i][j] for i in I})[:-1]:
                a=[i for i in I if X[i][j]<=t];b=[i for i in I if X[i][j]>t]
                if min(len(a),len(b))<6:continue
                counters[1]+=1
                x,l=tree(a,h-1);y,r=tree(b,h-1)
                if x+y+1.5<opt[0]-1e-10:opt=x+y+1.5,[j,t,l,r]
        return opt
    I=list(range(len(X)))
    return dict(fixed=leaf(I)[1],tree=tree(I,2)[1],features=fields,counts=counters)
def choose(model,n,A):
    w=model['tree'];fee=0
    if isinstance(w,list):
        X=features(n,A);fee=n+len(A)+X[2]
        while isinstance(w,list):
            j,t,l,r=w;w=l if X[j]<=t else r;fee+=1
    return w,fee
if __name__=='__main__':
    t=now();Y=[];tm=[];X=[]
    for idx,(n,A) in enumerate(read('train.json')):
        D={};T={};X.append(features(n,A))
        for arm in arms:
            D[arm],proof,T[arm]=run(n,A,arm)
        assert len({r['answer'] for r in D.values()}-{'cap'})<=1
        Y.append(D);tm.append(T)
        if idx%12==11:print('trained',idx+1,flush=True)
    s=now();model=learn(X,Y);total=now()-t
    print(model);write('fit_ns.json',dict(total=total,fit=now()-s,times=tm))
    write('model.json',model);write('trials.json',Y);write('features.json',X)
