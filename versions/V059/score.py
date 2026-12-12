from plan import *
from statistics import mean
import csv
def storecsv(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def evaluate(q,T):
    K=[g for g,v in enumerate(q['sizes']) for _ in range(v)]
    D,F=q['D'],q['F'];n=len(D);S=set(map(tuple,q['rules']));E=set(map(tuple,q['affine']))
    R={(b,g):Counter() for b in [4,8,0] for g in range(4)}
    h8=[0]*4;cases=Counter()
    def visit(j,H,d,path,y,cost):
        if j<0:
            assert H==[-1-j]
            cases[d]+=1
        if d in (4,8) or j<0:
            for b in (4,8,0):
                if (not b and j>=0) or (b and (d>b or (d<b and j>=0))):continue
                lo=K[H[0]];hi=K[H[-1]];p=F[H[0]]
                if b:
                    def hit(L,a,k):
                        return any((m,y&m) in L for z in range(a,k+1) for s in combinations(path,z) for m in [sum(1<<v for v in s)])
                    tiny=hit(S,1,3);aff=bool(E) and hit(E,4,4)
                    assert not tiny or lo>0
                for h in H:
                    g=K[h];r=R[b,g]
                    r['count']+=1;r['labels']+=d;r['points']+=cost
                    r['max']=max(r['max'],d)
                    if not b:continue
                    r['tiny']+=tiny;r['any']+=lo>0;r['known']+=lo==hi
                    r['extra']+=bool(lo&~g);r['left']+=len(H);r['exact']+=len(H)==1
                    r['affine']+=aff;r['errors']+=(p^F[h]).bit_count();r['unseen']+=n-d
                    if b==8 and tiny:h8[g]|=1<<h
        if j<0:return
        x,p,z=T[j];assert x not in path
        yes=[];no=[]
        for h in H:(yes if F[h]>>x&1 else no).append(h)
        for V,i,Y in [(yes,p,y|1<<x),(no,z,y)]:
            if V:visit(i,V,d+1,path+[x],Y,cost+D[x].bit_count())
            else:assert i is None
    visit(0,list(range(len(F))),0,[],0,0)
    out=[]
    for (b,g),r in R.items():
        n0=q['sizes'][g];assert r['count']==n0
        z=dict(budget=b,group=g,n=n0,max=r['max'])
        for k in ['labels','points','tiny','any','known','extra','left','exact','affine']:
            z[k]=r[k]/n0 if b or k in ('labels','points') else ''
        z['error']=r['errors']/max(1,r['unseen']) if b else ''
        out.append(z)
    return out,h8,dict(cases)
def stress(q,name):
    if name in names[:2]:rows=external(name)
    elif name=='arithmetic':rows=enumerate(range(65536))
    else:
        D=q['D'];rows=[]
        for k in range(16):
            rows.extend([(str(k)+op,sum(1<<i for i,x in enumerate(D) if (x.bit_count()==k if op=='=' else x.bit_count()>=k))) for op in ('=','>=')])
        rows.append(('odd',sum(1<<i for i,x in enumerate(D) if x.bit_count()%2)))
        rows.extend([('comp'+str(j),sum(1<<i for i,x in enumerate(D) if sub(x,w) or sub(w,x))) for j,w in enumerate(D)])
    return sorted({h for _,h in rows}-set(q['F']))
def run():
    records=[];tot=[];pairs=[];logs={}
    for name in domains:
        q=load(name+'.json');Z=stress(q,name);hits={}
        print(name,'@4 @8 any8 known8 singleton8 ambiguity8 error8 labels points worst external-empty',flush=True)
        for a in arms:
            T=load(name+'_'+a+'.json')['tree']
            L,hits[a],depth=evaluate(q,T);records.extend([dict(domain=name,policy=a,**r) for r in L])
            fail=0;asked=0
            for f in Z:
                j=0
                while j!=None and j>=0:
                    x,y,no=T[j];j=y if f>>x&1 else no;asked+=1
                if j==None:fail+=1
                else:assert q['F'][-1-j]!=f
            logs[name+'_'+a]=dict(depth=depth,outside=len(Z),empty=fail,wrong=len(Z)-fail,calls=asked)
            def avg(k,b):return mean(r[k] for r in L if r['budget']==b and r['group'])
            row=dict(domain=name,policy=a,proof4=avg('tiny',4),proof8=avg('tiny',8),reject8=avg('any',8),
                     group8=avg('known',8),exact8=avg('exact',8),left8=avg('left',8),error8=avg('error',8),
                     labels=avg('labels',0),points=avg('points',0),worst=max(depth),outside_empty=fail)
            tot.append(row);print(a,*(round(x,5) for x in list(row.values())[2:]),flush=True)
        for a in arms:
            for b in arms:
                for g,z in enumerate(q['sizes']):
                    u=hits[a][g];v=hits[b][g]
                    pairs.append(dict(domain=name,first=a,second=b,group=g,n=z,first_only=(u&~v).bit_count(),second_only=(v&~u).bit_count(),both=(u&v).bit_count(),neither=z-(u|v).bit_count()))
    storecsv('results.csv',records);storecsv('summary.csv',tot);storecsv('paired.csv',pairs);save('stress.json',logs)
if __name__=='__main__':
    t=now();run();save('score_ns.json',now()-t)
