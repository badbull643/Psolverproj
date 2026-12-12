import json,csv,statistics
from grammar import *
def load(p):return json.load(open(p+'.json'))
rows=load('test')
M=load('orders')
methods='short semantic random individual pooled type swap oracle'.split()
train={str(V) for f,i,V,spec in inputs(False)}
def diff(data,k):
    return [sum((r['scores']['type'][1]-r['scores'][k][1])*j>0 for r in data) for j in [1,-1]]
with open('scores.csv','w',newline='') as h:
    w=csv.writer(h);w.writerow(['family','budget','raw_ties','achievable','colour','colour_only','grammar_only']+methods)
    for f in families:
        d=[r for r in rows if r['family']==f]
        print(f,'distinct',len({str(r['V']) for r in d}),'train overlap',sum(str(r['V']) in train for r in d),'types',[(k,sum(r['kind']==k for r in d)) for k in ['function','bijection','other']])
        for i,b in enumerate([4,16,64]):
            a=[f,b]+[sum(x[k] for x in d) for k in ['ties','possible','colour','colour_only','grammar_only']]+[sum(x['scores'][k][i] for x in d) for k in methods]
            w.writerow(a)
            if i==1:print(*a)
        print('type wins/loss',[(k,diff(d,k)) for k in ['pooled','individual','semantic','swap']])
        print('no distinction',sum(r['possible']==0 for r in d),'bounds',[sum(r['layers'][i][2] for r in d) for i in range(4)])
        for k in ['type','pooled']:
            exp=0
            for x in d:
                n=x['ties']
                for a,b in M[x['kind'] if k=='type' else k]['prob'][:16]:
                    if b:n*=1-a/b
                exp+=x['ties']-n
            print(k,'predicted hits',round(exp,1))
T=load('testing_ns')
print('test total',T['total']/1e9,'seconds')
print('timings ms',[(k,round(sum(x[k] for x in T['rows'])/1e6,2)) for k in T['rows'][0]])
print('semantic calls',sum(x['layers'][-1][1] for x in rows))
print('unique orders')
for k in M:
 print(k,[(i,name(t)) for i,t in enumerate(M[k]['seq'][:16],1) if t in M[k]['picks']])
