import json,csv
from collections import Counter
from statistics import median
from pathlib import Path
def read(x):return json.loads(Path(x+'.json').read_text())
T=read('times');D=read('records')
R=list(csv.DictReader(open('scores.csv')))
def report(L):
    for a in dict.fromkeys(x['arm'] for x in L):
        K=[x for x in L if x['arm']==a];keys=[r['case']+':'+a for r in K]
        sums=[[sum(T['rows'][k][rep][m] for k in keys) for rep in range(3)] for m in range(3)]
        print(a,len(K),*[sum(int(r[j]) for r in K) for j in ['fits','oracle','examples','fail','states','systems','cores','materialised','plans','basis_points']],*[round(median(s)/1e6,2) for s in sums],round(median([sum(q) for q in zip(*sums[:2])])/1e6,2))
S=[x for x in R if int(x['N'])<64];G=[x for x in R if int(x['N'])==64]
print('arm cases fits calls distinct fails states systems cores materialised plans basis_points construction_ms check_ms oracle_within_build_ms total_ms')
for group in [S,G]:report(group)
by={r['case']:{v['arm']:v for v in R if v['case']==r['case']} for r in R}
for g in (S,G):
    print('depth, parity',Counter((by[r['case']].get('direct',{}).get('score','?'),r['score']) for r in g if r['arm']=='hull'))
    print('weight',Counter(r['weight'] for r in g if r['arm']=='point'))
    for m in dict.fromkeys(r['case'].split('_')[1] for r in g):
        K=[r for r in g if m==r['case'].split('_')[1] and r['arm']=='point']
        print(m,Counter((by[r['case']].get('direct',{}).get('score','?'),r['score']) for r in K))
print('canonical vs actual',Counter((v['direct']['score'],v['canonical']['score']) for v in by.values() if 'direct' in v))
for arm in ('first','batch','joint'):
    L=[r for r in S if r['arm']==arm and int(r['score'])>0]
    print(arm,len(L),'exact pack',sum(r['score']==r['pack'] for r in L),'bounds',Counter((r['pack'],r['score']) for r in L))
    print('cores',Counter(len(b) for r in S if r['arm']==arm for P,b in D[r['case']+':'+arm]['cores']))
print('generation ns',T['generation'])
for k in ['pick_three_4','match_three_5','path_three_6','pick_three_24']:
 print(k,[(v['arm'],v['score'],v['examples'],v['oracle'],v['weight']) for v in by[k].values() if v['arm'] in ('first','joint','point','hull')],D[k+':point']['result'])
