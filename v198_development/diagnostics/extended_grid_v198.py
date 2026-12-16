"""Post-primary diagnostic only: replace finite domains, independently
execute exported conditional programs. No tuning or universal claim."""
import itertools,json,collections
from pathlib import Path
from psolve import base_objects as O,growth as G
from score_v185 import term,program
ROOT=Path(__file__).resolve().parents[1]
def rows_of(inp):
    v=[-11,-7,0,5,12]
    return itertools.product(*(v if x['type']=='int' else [False,True] if x['type']=='bool' else list(itertools.product(v,v)) for x in inp))
def main():
    j={(x['cohort'],x['id']):x for x in json.load(open(ROOT/'cases/v198_jobs.json'))}
    results=json.load(open(ROOT/'summary_v198.json'))['rows'];out=[]
    for r in results:
        if r['mode']!='repair' or not r['conditional_success']:continue
        d=json.load(open(ROOT/j[r['cohort'],r['id']]['input']))
        raw=json.load(open(ROOT/'results_v198'/r['cohort']/r['mode']/r['id']/'answer.json'))
        a=O.Arena();c=a.value(a.unpack(raw['certificate']).args[1].args[1]);defs={x['name']:x for x in c['definitions']}
        bad=[];strict=[False,False];n=0
        for row in rows_of(d['inputs']):
            n+=1;e={'x'+str(i):v for i,v in enumerate(row)};v=program(c['program'],row,defs)
            if 'condition' in d:
                ok=G.typed(v,d['output']) and term(d['condition'],dict(e,result=v)) is True
            else:
                x,y,z=(term(d[k],e) for k in ('antecedent','alternative','conclusion'))
                ok=type(v) is bool and (not x or v) and (not(v or y) or z)
                strict[0]|=bool(v and not x);strict[1]|=bool(z and not v)
            if not ok:bad.append(row)
        out.append(dict(cohort=r['cohort'],id=r['id'],family=r['family'],rows=n,violations=len(bad),examples=bad[:5],strict=None if 'condition' in d else all(strict)))
    (ROOT/'diagnostics/extended_grid.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    for f in ('design','cut'):
        z=[x for x in out if x['family']==f]
        print(f,len(z),'zero violations',sum(x['violations']==0 for x in z),'rows',sum(x['rows'] for x in z),'violations',sum(x['violations'] for x in z),'strict failure',sum(x['strict'] is False for x in z))
if __name__=='__main__':main()
