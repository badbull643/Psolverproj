"""Independent cross-checks for all decisive benchmark records and extra algorithms."""
import json,random
from pathlib import Path
from engine import *
from stronger import mitm,canonical_problem
from sparse_basis import sparsify
ROOT=Path(__file__).parent

def main():
    pr=json.loads((ROOT/'protocol.json').read_text());r=json.loads((ROOT/'results.json').read_text());strong=json.loads((ROOT/'stronger_results.json').read_text());sp=json.loads((ROOT/'sparse_basis_results.json').read_text());mit={x['task']:x for x in strong['mitm']};ts={x['id']:x for x in pr['tasks']};pos=neg=unknown=0
    for x in r:
        t=ts[x['task']];e=x['affine'];g=x['graph'];q=mit.get(x['task'],{})
        ref=None
        if g is not None:ref=g['minimum'] is not None and g['minimum']<=t['bound']
        elif e['status']=='exact':ref=e['minimum']<=t['bound']
        elif q.get('status')=='excluded-within-bound':ref=False
        elif q.get('status')=='solved':ref=True
        if q.get('status')=='solved':assert valid(t,q['support'])
        for z in x['runs']:
            if z['status']=='solved':assert valid(t,z['support']);assert ref is not False;pos+=1
            elif z['status']=='excluded-within-bound':assert ref is False;neg+=1
            else:unknown+=1
    rng=random.Random(72400)
    for j in range(120):
        n=rng.randint(3,11);m=rng.randint(3,7);t=dict(rows=m,columns=[rng.randrange(1<<m) for _ in range(n)],target=rng.randrange(1<<m),bound=rng.randrange(n+1));expected=any(valid(t,x) for x in range(1<<n));q=mitm(t);assert (q['status']=='solved')==expected;assert q['status']!='unknown'
        S,z=sparsify(mix(t,j),10000);assert rref(equations(S),n)==rref(equations(t),n)
        assert canonical_problem(t)['columns']==canonical_problem(mix(t,j))['columns']
        for x in range(1<<n):assert valid(t,x)==valid(S,x)
    out=dict(primary_positive_certificates=pos,primary_exclusions_independently_confirmed=neg,primary_unknowns=unknown,extra_exhaustive_mitm_and_basis_checks=120);(ROOT/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
if __name__=='__main__':main()
