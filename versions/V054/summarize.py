from study import *
import statistics,csv
rows=json.load(open('test.json'))
dev={str(x['M']) for x in json.load(open('development.json'))}
L=json.load(open('orders.json'))
types=list(rows[0]['results'])
def solved(r,k,i=1):return r['results'][k]['hit'][i]&r['hard']
def used(r,j):
    d=r['results']['typed']
    if j<=d['seed_end']:return {j} if j else set()
    _,a,b,_=d['steps'][j-1]
    return used(r,a)|used(r,b or 0)
def levels(r,j):
    d=r['results']['typed']
    if j==0:return 0
    op,a,b,_=d['steps'][j-1]
    return int(op=='&')+max(levels(r,a),levels(r,b or 0))
w=csv.writer(open('scores.csv','w',newline=''))
w.writerow(['family','method','budget','all_hits','hard_hits','all_possible','hard_possible'])
for f in families+['all']:
    X=[r for r in rows if r['family']==f or f=='all']
    h=sum(r['hard'].bit_count() for r in X)
    P=sum(r['possible'].bit_count() for r in X)
    print(f,len(X),'systems with hard',sum(bool(r['hard']) for r in X),'distinct',len({str(x['M']) for x in X}),'development overlap',sum(str(x['M']) in dev for x in X),'high',sum(high(r['M']) for r in X))
    print('pairs',sum(len(reference(x['M'])) for x in X),'paths/possible/hard/colour',*[sum(r[k].bit_count() for r in X) for k in ['paths','possible','hard','colour']])
    print('no new',sum(r['possible']==0 for r in X),'word family max',max(r['words'] for r in X))
    print('min',Counter(v for r in X for v in r['mincost'].values()))
    for k in types+['random']:
        total=[];strict=[]
        for i,b in enumerate([16,32,64,'end']):
            if k!='random':
                u=sum(r['results'][k]['hit'][i].bit_count() for r in X)
                v=sum(solved(r,k,i).bit_count() for r in X)
            elif i<3:
                u,v=[sum(x[i][j] for r in X for x in r['random'])/16 for j in (0,1)]
            else:u,v=P,h
            total.append(u);strict.append(v)
            w.writerow([f,k,b,u,v,P,h])
        if k!='random':
            exact=[(cost,r['mincost'][i]) for r in X for i,(_,cost) in r['results'][k]['first'].items() if r['mincost'][i]!=None]
            extra=[sum(len(r['results'][k]['steps']) for r in X),sum(a==b for a,b in exact),len(exact)]
        else:extra=[]
        print(k,strict,total,extra)
    print('typed wins/losses at 32',[(k,*[sum((solved(r,'typed').bit_count()-solved(r,k).bit_count())*s>0 for r in X) for s in [1,-1]]) for k in types])
    a=[(r,j) for r in X for j,c in r['results']['typed']['first'].values() if j<=32]
    print('typed at32 use seeds',sum(bool(used(r,j)) for r,j in a),'nontrivial',sum(any(len(L[str(high(r['M']))]['seq'][s-1])>1 for s in used(r,j)) for r,j in a),'& heights',Counter(levels(r,j) for r,j in a))
