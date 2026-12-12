"""Generate tables from the frozen scores. No solving. Uses the original recorded timings."""
from audit65 import read,folder,root,modes,audit
from math import prod
from collections import Counter
from itertools import combinations
import json,csv
def write(name,L):
    with (root/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(L[0]));w.writeheader();w.writerows(L)
def gm(a):return round(prod(a)**(1/len(a)),6) if a else ''
def total(L,k):return sum(r[k] for r in L)
def calc():
    audit()
    arr=[];ext=[];diagnostics=[];trace=[];sens=[];pairs=[];agg=[]
    for (t,f,i,s,(n,A)),res,T,lock in read():
        R=res['runs'];ref=res['reference']
        ext.append(dict(trial=t,family=f,seed=s,graph=int(all(a.bit_count()==2 for a in A)),tutte=int(ref['tutte'] is not None),tutte_ns=T['external'][0],highs=ref['highs'],yes=int(ref['selection'] is not None),highs_ns=T['external'][1]))
        for aff,d in zip((True,False),res['diagnostic']):
            diagnostics.append(dict(trial=t,family=f,seed=s,arm='affine' if aff else 'plain',outcome=d['result'],form=d['class'],search=d['cost'],check=d['audit'],ns=T['plain'+str(aff)],byte_count=len(json.dumps(d,separators=(',',':')))))
        for mode in modes:
            q,(P,D,C)=R[mode]
            cats=dict(search=C['search'],signed=sum(C.get(k,0) for k in ('zops','zscan','zinit','witness_check')),
                      setup=sum(C.get(k,0) for k in ('modwork','remap','pivot','round','split')),
                      synthesis=sum(C.get(k,0) for k in ('gate_check','terms','probe')),
                      quadratic=sum(C.get(k,0) for k in ('build','reduce','extract')),
                      checking=q['verify']+q['trail_check'])
            assert sum(cats.values())==q['work']
            arr.append(dict(trial=t,family=f,seed=s,arm=mode,**q,**cats,mask_bits=C.get('pair_peak',0),engine_ns=T[mode][0],check_ns=T[mode][1],elapsed_ns=sum(T[mode])))
            if mode=='guided':
                if q['tried']:phase='quadratic proof' if P[0]=='quad' else 'quadratic budget'
                elif q['stop']:phase=q['stop']
                elif q['extra']:phase='root parity' if P[0]=='no' and P[1][str((1<<n)-1)][:2]==['mod',2] else 'other'
                else:phase='early'
                trace.append(dict(trial=t,family=f,seed=s,route=phase,answer=q['answer'],root=q['root'],child=q['child'],term=q['term'],
                   plain_form=res['diagnostic'][-1]['class'] if res['diagnostic'] else '',prefix_subset=cats['signed']+cats['setup'] if q['tried'] else 0,
                   projection=cats['quadratic'],final_check=q['verify'],proof_rows=len(P[1]) if P[0]=='quad' else 0,
                   **{k:R[k][0]['work'] for k in modes}))
    for t in 'AB':
        S=[x for x in arr if x['trial']==t]
        for f in ['all']+sorted({x['family'] for x in S}):
            group={m:[x for x in S if x['arm']==m and f in ('all',x['family'])] for m in modes}
            for a,b in combinations(modes,2):
                same=[(x,y) for x,y in zip(group[a],group[b]) if 'cap' not in (x['answer'],y['answer'])]
                pairs.append(dict(trial=t,family=f,a=a,b=b,common=len(same),a_gm=gm([x['work'] for x,y in same]),b_gm=gm([y['work'] for x,y in same]),a_total=sum(x['work'] for x,y in same),b_total=sum(y['work'] for x,y in same)))
            for m,L in group.items():
                n=len(L);Q=[x for x in L if x['answer']!='cap']
                for penalty in (10**6,10**7,10**8):
                    a=[max(x['work'],penalty if x['answer']=='cap' else 0) for x in L]
                    sens.append(dict(trial=t,family=f,arm=m,penalty=penalty,score_gm=gm(a),score_mean=round(sum(a)/n,3),work_mean=round(total(L,'work')/n,3),work_total=total(L,'work'),score_total=sum(a)))
                z=[(a['score']>b['score'])-(a['score']<b['score']) for a,b in zip(group['guided'],L)]
                agg.append(dict(trial=t,family=f,arm=m,cases=n,solved=len(Q),caps=n-len(Q),gm=gm([x['score'] for x in L]),
                               **{k:total(L,k) for k in ['work','states','engine_ns','check_ns','elapsed_ns','bytes','search','signed','setup','synthesis','quadratic','checking','tried']},
                               quad_proofs=sum(x['proof']=='quad' for x in L),growth_stops=sum(x['stop']=='growth' for x in L),work_stops=sum(x['stop']=='work' for x in L),integer_peak=max(x['peak'] for x in L),mask_bits=max(x['mask_bits'] for x in L),guided_cheaper=z.count(-1),ties=z.count(0),guided_dearer=z.count(1)))
    with (folder/'summary.csv').open() as h:
        for r,a in zip(csv.DictReader(h),agg,strict=True):
            assert all(r[k]==str(a[k]) for k in ('trial','family','arm','caps'))
            assert abs(float(r['gm'])-a['gm'])<2e-6 and int(r['spent'])==a['work']
    for name,L in [('costs',arr),('performance',agg),('penalties',sens),('common',pairs),('references',ext),('construction',diagnostics),('pathways',trace)]:write(name,L)
    for t in 'AB':
        print('TRIAL',t)
        L=[x for x in trace if x['trial']==t];exts=[x for x in ext if x['trial']==t]
        print('paths',Counter(x['route'] for x in L))
        print('references', {k:total(exts,k) for k in ['graph','tutte','tutte_ns','yes','highs_ns']},'graph-only ns',sum(x['tutte_ns'] for x in exts if x['graph']))
        for arm in ['affine','plain']:
            D=[x for x in diagnostics if x['trial']==t and x['arm']==arm]
            print(arm,Counter((x['outcome'],x['form']) for x in D),{k:total(D,k) for k in ['search','check','ns','byte_count']})
        print('arm resolved gm raw avg seconds peak mask workstops growthstops')
        for x in agg:
            if x['trial']==t and x['family']=='all':
                print(x['arm'],x['solved'],round(x['gm']),round(x['work']/24),round(x['elapsed_ns']/1e9,4),x['integer_peak'],x['mask_bits'],x['work_stops'],x['growth_stops'])
                if x['arm']=='guided':print('parts', {k:x[k] for k in cats})
        print('paired GM vs mrv, wait on common')
        for x in pairs:
            if x['trial']==t and x['family']=='all' and x['b']=='guided':print(x['a'],x['common'],x['a_gm'],x['b_gm'])
        a=[x for x in L if x['prefix_subset']]
        print('prefix already exceeds mrv',sum(x['prefix_subset']>x['mrv'] for x in a),'of',len(a))
        print('final check exceeds mrv',sum(x['final_check']>x['mrv'] for x in a if x['proof_rows']))
        print('min prefix/mrv',min(x['prefix_subset']/x['mrv'] for x in a))
        print('Tried projections vs mrv',[(x['seed'],x['guided'],x['mrv']) for x in a if x['proof_rows']])
    b=[x for x in arr if x['trial']=='B']
    ratio=prod(x['score'] for x in b if x['arm']=='guided')/prod(x['score'] for x in b if x['arm']=='mrv')
    print('B crossover',1e7*ratio**(1/3))
    print('all routes',Counter(x['route'] for x in trace))
    print('projection share',total([r for r in arr if r['arm']=='guided'],'quadratic')/total([r for r in arr if r['arm']=='guided'],'work'))
if __name__=='__main__':calc()
