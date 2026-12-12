import csv
from collections import defaultdict,Counter
from maps import families
from method import ARMS
from audit import table
def load(p):
    with open(p+'.csv') as f:return [{k:int(v) if v.isnumeric() else v for k,v in r.items()} for r in csv.DictReader(f)]
def main():
    S=load('steps');T=load('transfer');pre={};U=[];thresholds=[]
    for r in S:
        key=r['seed'],r['kind'],r['arm']
        if r['j']==0:acc=Counter()
        for k in ('calls','local','check','solver_ns','verify_ns','oracle_ns','hit'):acc[k]+=r[k]
        if r['j']==0:continue
        v={k:r[k] for k in ('seed','family','n','kind','arm','j','slots','cold_rank','minimum_so_far')}
        v.update(**dict(acc))
        for price in [1,100,10000]:
            v['p'+str(price)]=v['calls']*price+v['local']+v['check']
        pre[key+(v['j'],)]=v;U.append(v)
    table('prefix',U)
    final=[x for x in U if x['j']==12]
    for z in final:
        if z['arm']!='orbit':continue
        a=z['seed'];kind=z['kind']
        for m in ARMS:
            if m=='orbit':continue
            for price in (1,100,10000):
                k='p'+str(price)
                deltas=[pre[a,kind,'orbit',j][k]-pre[a,kind,m,j][k] for j in range(1,13)]
                thresholds.append(dict(seed=a,family=z['family'],kind=kind,competitor=m,price=price,
                    initial=deltas[0],final=deltas[-1],first_win=next((i+1 for i,d in enumerate(deltas) if d<0),''),
                    sustained=next((i+1 for i in range(12) if max(deltas[i:])<0),''),
                    outcome='win' if deltas[-1]<0 else 'loss' if deltas[-1]>0 else 'tie'))
    table('crossover',thresholds)
    M=[]
    for k in ('mixture','independent'):
        for f in ('all',)+families:
            for j in range(1,13):
                for m in ARMS:
                    L=[x for x in U if x['kind']==k and x['j']==j and x['arm']==m and f in ('all',x['family'])]
                    M.append(dict(kind=k,family=f,j=j,arm=m,streams=len(L),**{a:sum(x[a] for x in L) for a in ['calls','local','check','hit','slots','p1','p100','p10000','minimum_so_far','cold_rank','solver_ns','verify_ns','oracle_ns']}))
    table('totals',M)
    for k in ('mixture','independent'):
        print(k,'arm calls local verify hits slots p1 p100 p10000 cost_ms + verify_ms')
        for x in M:
            if x['kind']==k and x['family']=='all' and x['j']==12:
                print(*[x[a] for a in ('arm','calls','local','check','hit','slots','p1','p100','p10000')],round(x['solver_ns']/1e6,2),round(x['verify_ns']/1e6,2))
        print('aggregate prefix wins at 100')
        for m in ARMS:
            if m=='orbit':continue
            def curve(a):return [r['p100'] for r in M if r['kind']==k and r['family']=='all' and r['arm']==a]
            print(m,[j+1 for j,(a,b) in enumerate(zip(curve('orbit'),curve(m))) if a<b],dict(Counter(t['outcome'] for t in thresholds if t['price']==100 and t['competitor']==m and t['kind']==k)))
        for f in families:
            L=[x for x in M if x['kind']==k and x['family']==f and x['j']==12]
            x=next(z for z in L if z['arm']=='orbit')
            print(f,'cold vs extra',x['cold_rank'],x['minimum_so_far'],'winner',min(L,key=lambda r:r['p100'])['arm'],[r['p100'] for r in L])
    Z=[]
    for f in families:
        for g in families:
            L=[x for x in T if x['domain']==f and x['destination']==g]
            Z.append(dict(source=f,target=g,count=len(L),passed=sum(x['valid'] for x in L),identical=sum(x['identical'] for x in L),calls=sum(x['calls'] for x in L),local=sum(x['local'] for x in L)))
    table('transfer_matrix',Z)
    for z in Z:
        if z['passed']:print(z)
if __name__=='__main__':main()
