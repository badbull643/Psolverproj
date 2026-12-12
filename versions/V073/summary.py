from audit import *
import csv,statistics
T=load('times');R=T['rows'];K=load('audit');Q=load('diagnostic');P=load('plans')
G={k:[i for i in K if i.startswith(k)] for k in ('design','mixed','old')}
G['fresh']=G['design']+G['mixed']
G['hard']=[i for i in G['fresh'] if K[i]['category'] in ('one','higher','beyond')]
G['extra']=[i for i in G['fresh'] if K[i]['category']=='one']
rows=list(csv.DictReader(open('results.csv')))
print('input generation ms',T['generation']/1e6)
out=[]
for g,U in G.items():
    print(g,len(U),Counter((K[k]['category'],K[k]['tree']) for k in U))
    print('denials, linear, quadratic, unsafe, timings',*[sum(Q[k][h] for k in U) for h in ('full','affine','quadratic')],sum(bool(Q[k]['false_pass']) for k in U),[round(sum(a for a,k in zip(s,K) if k in U)/1e6,2) for s in zip(*load('diagnostic_times').values())])
    print('optimal fixed, adaptive restricted, free',Counter(tuple(Q[k][h][0] for h in ('gate','pairtree','tree')) for k in U if 'gate' in Q[k]))
    print('arm solved ms reads xors gates rankprice refuted tried corrections checked left')
    for arm in dict.fromkeys(z['arm'] for z in rows):
        L=[r for r in rows if r['arm']==arm and r['case'] in U];S=[r for r in L if r['status']!='no']
        tot=lambda f:round(statistics.median(sum(f(R[k+':'+arm][j]) for k in U) for j in range(3))/1e6,4)
        data=dict(group=g,arm=arm,n=len(U),solved=len(S),ms=tot(sum),compile=tot(lambda a:a[0]),solve=tot(lambda a:a[1]),check=tot(lambda a:a[2]))
        for key in list(L[0])[6:]:data[key]=sum(int(r[key]) for r in (S if key in ('reads','xors','gates','rankprice') else L))
        data['rank_over_one']=sum(int(r['rankprice'])>1 for r in S)
        out.append(data)
        print(arm,len(S),*[data[h] for h in 'ms reads xors gates rankprice refuted tried corrections checked_relations left'.split()])
    print('guided menu',Counter(bool(e['menu']) for k in U for e in P[k+':guided']['proof']))
with open('aggregates.csv','w',newline='') as f:
    w=csv.DictWriter(f,list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
for k in G['extra']:
    if Q[k]['gate'][0]>Q[k]['pairtree'][0]:print('gap',k,Q[k]['gate'][0],Q[k]['pairtree'][0])
print('extra tree',Counter(k.split('_')[1] for k in G['fresh'] if K[k]['tree'] and K[k]['category']=='many'))
print('rank overshoot',[(k,P[k+':quad']['answer']) for k in G['extra'] if next(int(z['rankprice']) for z in rows if z['case']==k and z['arm']=='quad')>1])
