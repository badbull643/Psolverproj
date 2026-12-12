import csv,json
from collections import Counter
def get(name):return json.load(open(name+'.json'))
for f in ['proof','extra','query']:
 R=list(csv.DictReader(open(f+'.csv')));T=get(f+'_time');t=T if f=='extra' else T['rows']
 arms=list(dict.fromkeys(x['arm'] for x in R))
 if f=='query':
    groups={'all':lambda r:True,'plane_only_catalogue':lambda r:r['wide']=='0','mixed':lambda r:r['wide']=='1','unknown':lambda r:r['known']=='0','clean':lambda r:r['kind']=='clean'}
    cols=['asked','done12','done64','resolve','tested']
 elif f=='proof':
    groups={'all':lambda r:True,'short':lambda r:r['family'] not in ('wide','false'),'short excluding example':lambda r:r['family'] not in ('wide','false','example')}
    cols=['proved','early','tries','intermediate','indexed','bags','skipped','clause_tests','row_probes']
 else:
    groups={'exposed':lambda r:not r['family'].startswith('extra'),'repeat':lambda r:r['family']=='repeat','new':lambda r:r['family'].startswith('extra'),'new short':lambda r:r['family'].startswith('extra') and r['family']!='extra4'}
    cols=['ok','tries','intermediate','indexed','degree_skip','forced_splits']
 for key,fun in groups.items():
    print(f,key,'n',*cols,'time fields ms')
    for a in arms:
        w=[(x,y) for x,y in zip(R,t) if x['arm']==a and fun(x)]
        print(a,len(w),*[sum(int(x[k]) for x,y in w) for k in cols],*[round(sum(y[i] for x,y in w)/1e6,3) for i in range(len(t[0]))])
 if f=='query':
    print('catalogue setup ms',sum(v for k,v in T['prep'].items() if type(v)==int)/1e6)
    print('fresh setup ms',[sum(v[i] for k,v in T['prep'].items() if type(v)==list)/1e6 for i in range(3)])
    for a in ('protect','quadratic'):
        for g in (True,False):
            G={k:v[a] for k,v in get('repair').items() if ('silent' in k)==g}
            print(a,'old' if g else 'new',Counter(v['status'] for v in G.values()),sum(v['result']['cost'].get('tried',0) for v in G.values()),[round(sum(T['repair'][k][a][i] for k in G)/1e6,3) for i in range(2)])
for k,v in get('old').items():print(k,v['prefix_merge'],v['paid'],len(v['new']),v['worst'])
