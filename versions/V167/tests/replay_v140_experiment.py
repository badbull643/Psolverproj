"""Exact deterministic replay; historical CPU measurements are observational."""
import hashlib,json
from psolve import composition as C,terms as T,reasoning as R
from psolve.spec import Spec
from composition_experiment import ROOT,FIXTURE,OLD,read,digest,path,shape,validate_truth,case

def main():
    f=read(FIXTURE);z=read(ROOT/'composition_experiment.json')
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();from pathlib import Path
        assert d==digest(Path(p))
    assert z['fixture_sha256']==digest(FIXTURE) and f['search_grammar']==C.GRAMMAR
    tr=[shape(r,f) for r in f['train']];va=[shape(r,f) for r in f['validation']]
    learned=C.synthesize(tr);r=learned['recipe'];learned['name']='relation_recipe_'+hashlib.sha256(C.canonical(r).encode()).hexdigest()[:16]
    assert learned==z['training']
    assert read(ROOT/'learned_recipe.json')==dict(name=learned['name'],recipe=r,source_fixture=digest(FIXTURE),selection_query=learned['query'],witness=learned['witness'])
    assert [C.verify_profile(C.exact_profile(sh,r)) for sh in tr]==z['training_proofs']
    assert [dict(index=q['index'],checks=[validate_truth(s,q['recipe']) for s in va]) for q in learned['records'] if q['ok']]==z['validation']
    print('frozen recipe search replay',len(learned['records']),learned['admitted'],learned['name'],flush=True)
    def compare(got,expected):
        got=dict(got);expected=dict(expected)
        got.pop('construction_cpu_ns');expected.pop('construction_cpu_ns')
        assert C.canonical(got)==C.canonical(expected)
    old=read(OLD);prior=old['challenge']+old['transfer']
    assert len(prior)==len(z['prior'])
    for p,b in zip(prior,z['prior']):compare(case(p,f,r,p),b)
    assert len(f['new_transfer'])==len(z['new_transfer'])
    for p,b in zip(f['new_transfer'],z['new_transfer']):
        sh=shape(p,f);compare(case(p,f,r,kind='recipe' if sh.independent else 'local'),b)
    assert [a['encoding'] for a in z['unsupported']]==f['unsupported']
    for row in z['unsupported']:
        s=Spec(str(path(row['encoding'])))
        try:sh=C.shape(s.term,s.params,f['assignment_cap']);C.local_terms(sh,f['local_pattern_cap'])
        except C.Unsupported as exc:assert str(exc)==row['reason']
        else:raise AssertionError('unsupported accepted')
    print('V140 exact replay passed',dict(prior=len(z['prior']),transfer=len(z['new_transfer']),unsupported=len(z['unsupported']),
          existing_instantiation_steps=sum(x['proof']['instantiation_steps'] for x in z['prior']+z['new_transfer'])),flush=True)
if __name__=='__main__':main()
