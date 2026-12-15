"""Derive comparable checkpoint scores from saved records, not timings."""
from budget_naming_experiment import ROOT,read,frozen
from psolve import reasoning as R
import json
def summarize():
    f=frozen();out={}
    for tag in ('universal','fiber'):
        p=read(ROOT/(tag+'_primitive.json'));n=read(ROOT/(tag+'_named.json'))
        def score(v):return (v['rows'],v['elements'],v['primitive_cost'])
        target=min(score(z['depth'][-1]['selected']) for z in (p,n))
        r={}
        for mode,z in (('primitive',p),('named',n)):
            eligible=[v for v in z['valid'] if v['transportable'] and score(v)==target]
            first=min(eligible,key=lambda v:v['trial'],default=None)
            check=sum(len(v['checks']) for v in z['checked'].values())
            failed=sum('rejection' in x for v in z['checked'].values() for x in v['checks'])
            r[mode]=dict(final=z['depth'][-1],first_equal_best=first,
                         first_checkpoint=next((s for s in z['depth'] if s['selected'] and score(s['selected'])==target),None),
                         checked=check,rejected=failed)
        cases=read(ROOT/(tag+'_transfer.json'))
        for case in cases:
            assert len(case['records'])==len(f['solve_budgets'])
            assert case['fresh_source_visits']==3*case['cache']['source_visits']
        r['transfer']=[dict(row=c['row'],rows=len(R.decode(c['certificate']['candidate_rows'])),
              bounds=[[r['result']['lower'],r['result']['upper']] for r in c['records']],
              fresh_visits=c['fresh_source_visits'],store_visits=c['cache']['source_visits'],
              fresh_cpu_ns=sum(r['fresh_cpu_ns'] for r in c['records']),store_cpu_ns=sum(r['store_cpu_ns'] for r in c['records'])) for c in cases]
        out[tag]=r
    return out
if __name__=='__main__':
    out=summarize();(ROOT/'summary.json').write_text(json.dumps(out,indent=2))
    for k,v in out.items():
        for mode in ('primitive','named'):
            z=v[mode];first=z['first_equal_best'];s=z['first_checkpoint'];final=z['final']
            print(k,mode,'first',None if first is None else (first['trial'],first['surface_cost'],first['primitive_cost']), 'checkpoint',None if s is None else (s['depth'],s['elapsed_ns']/1e9),'final',final['trials'],final['reason'],final['elapsed_ns']/1e9,'certs',z['checked'],z['rejected'])
        for c in v['transfer']:print(c)
