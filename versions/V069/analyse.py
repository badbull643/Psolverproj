from collections import Counter
import json,csv
from pathlib import Path
def read(p):return json.loads(Path(p+'.json').read_text())
def rows(p):
    with open(p+'.csv') as f:return [{k:int(x) if x.isnumeric() else x for k,x in r.items()} for r in csv.DictReader(f)]
def ms(x):return round(x/1e6,3)
def report():
    tm=read('times')
    sets=rows('setup')
    print('setup totals ms',list(map(ms,map(sum,zip(*tm['present'].values())))),'prep',ms(tm['generation']),'timed',ms(tm['total']),'depth verification',ms(sum(tm['depth'])))
    print('basis moves',sum(r['moves'] for r in sets),'draws',sum(r['draws'] for r in sets),'catalogue attempts',sum(r['attempts'] for r in sets))
    sums=[]
    for p,c in [('learn','learning'),('construct','building')]:
        R=rows(p)
        for r,t in zip(R,tm[c]):
            r['solve']=t[0];r['teacher']=t[1] if p=='learn' else 0;r['verify']=t[-1]
        Q=sorted(set(r['arm'] for r in R))
        for key in ('all','minus_first','cube','edge','machine','conflict','overt','silent'):
            M=[r for r in R if (r['on'] and (key in ('all',r['domain']) or (key=='minus_first' and not r['case'].startswith('69040')))) or r['k']==key]
            if not M:continue
            print(p,key,len(M)//len(Q))
            for a in Q:
                L=[r for r in M if r['arm']==a]
                fields=['early','exact','calls','over','strict_more'] if p=='learn' else ['observations','outputs','steps','entries','checks','dual','xors']
                z={k:sum(r[k] or 0 for r in L) for k in fields}
                z.update({k+'_ms':ms(sum(r[k] for r in L)) for k in ('solve','teacher','verify')})
                s=Counter(r['final' if p=='learn' else 'status'] for r in L)
                print(a,*z.values(),dict(s))
                sums.append(dict(stage=p,subset=key,arm=a,n=len(L),**z,**s))
        main=[r for r in R if r['on']]
        field='calls' if p=='learn' else 'steps'
        for a in Q:
            T={(r['case'],r['arm']):r[field] for r in main}
            print('delta',a,Counter((r[field]>T[r['case'],a])-(r[field]<T[r['case'],a]) for r in main if r['arm']==('failure' if p=='learn' else 'repair')))
        if p=='learn':
            for a in Q:
                L=[r for r in main if r['arm']==a]
                print(a,'queries',max(r['calls'] for r in L),'minsum',sum(r['minimum'] for r in L),'at min',sum(r['over']==0 for r in L),'floor attainable by 12',sum(r['minimum']<=12 for r in L))
                print('by rank fraction',[(k,sum(r['early'] for r in L if min(3,r['k'])==k),sum(1 for r in L if min(3,r['k'])==k)) for k in range(4)])
        else:
            for a in Q:
                L=[r for r in main if r['arm']==a]
                print(a,'depth',Counter(r['depth'] for r in L),'minimum',sum(r['depth']==r['opt'] for r in L),'max moves',max(r['steps'] for r in L),'max columns',max(r['observations'] for r in L))
    with open('aggregate.csv','w',newline='') as f:
        w=csv.DictWriter(f,sorted(set().union(*(r.keys() for r in sums))),lineterminator='\n')
        w.writeheader();w.writerows(sums)
if __name__=='__main__':report()
