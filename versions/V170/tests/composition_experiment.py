"""Frozen V140 recipe discovery, stage proof replay and transfer."""
import json,hashlib,time
from pathlib import Path
from psolve import composition as C,terms as T,reasoning as R
from psolve.spec import Spec
ROOT=Path('runs/v140_development');FIXTURE=Path('tests/fixtures/v140_composition.json')
OLD=Path('runs/v139_development/projection_experiment.json')
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def path(n):
    for folder in ('encodings_T','tests/frontier_encodings','tests/composition_encodings'):
        p=Path(folder,n+'.py')
        if p.exists():return p
    raise ValueError(n)
def shape(row,f):
    return C.shape(Spec(str(path(row['encoding']))).term,row['parameters'],f['assignment_cap'])
def limits(f):return dict(node_cap=f['search_cap'],count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed'])
def independent_literal(sh,cap):
    t=sh.source;p=sh.parameters;D=T.fast(t.args[1])(p)
    if D.size()>cap:return None
    fn=T.fast(t.args[-1]);name=sh.subset.args[0];xs=[x for x in D if fn(dict(p,**{name:x}))]
    if t.op=='count':return len(xs)
    if t.op=='exists':return bool(xs)
    if t.op=='forall':return len(xs)==D.size()
    if t.op=='setof':return frozenset(xs)
    score=T.fast(t.args[2]);vs=[score(dict(p,**{name:x})) for x in xs]
    return (min(vs) if vs else None) if t.op=='minimum' else (max(vs) if vs else None) if t.op=='maximum' else sum(vs)
def validate_truth(sh,r):
    a,b,c,new=C.recipe_terms(sh,r);p=sh.parameters;v=C.eval_term(c,p)
    f=T.fast(C.interpret(sh,r,T.wrap(v)))
    table=C.truth(sh,4096)
    return dict(subsets=len(table),mismatches=sum(bool(f(dict(p,**{sh.subset.args[0]:x})))!=y for x,y in table))

def case(row,f,r,old=None,kind='recipe'):
    sh=shape(row,f);start=time.process_time_ns()
    cert=C.exact_profile(sh,r) if kind=='recipe' else C.local_certificate(sh,f['local_pattern_cap'])
    elapsed=time.process_time_ns()-start
    check=C.verify_profile(cert) if kind=='recipe' else C.local_check(cert)
    supports=C.positive_supports(sh,cert);res=C.backend(sh,supports,**limits(f))
    new=R.decode(cert['terms'])[-1];D=T.fast(sh.source.args[1])(sh.parameters)
    ordinary=None;literal=independent_literal(sh,f['literal_cap'])
    if D.size()<=f['relation_check_cap']:
        ordinary=C.eval_term(C.relation(sh.source,new),sh.parameters);assert ordinary is True
        assert R.same(C.eval_term(new,sh.parameters),literal)
    if literal is not None and res is not None:
        assert res['lower']<=literal<=res['upper']
        if res['status']=='exact':assert res['lower']==literal
    old_same=None
    if old is not None:
        cc=old['certificate'];g=R.decode(cc['ground'])
        expected=frozenset(frozenset(v for i,v in enumerate(g) if x['mask']&(1<<i)) for x in cc['conflicts'])
        assert supports==expected
        assert res is not None and all(res[k]==old['result'][k] for k in ('lower','upper','status','witness','search'))
        old_same=True
    data=dict(encoding=row['encoding'],parameters=row['parameters'],encoding_sha256=digest(path(row['encoding'])),kind=kind,
              certificate=cert,proof=check,supports=R.encode(supports),result=res,literal=R.encode(literal),
              ordinary_equivalence=ordinary,prior_result_equal=old_same,construction_cpu_ns=elapsed)
    print(row['encoding'],row['parameters'],kind,'assignments',check['assignments'],'supports',None if supports is None else len(supports),
          'patterns',check.get('unique_patterns'),'result',None if res is None else (res['lower'],res['upper']),
          'literal',literal,'prior',old_same,'equiv',ordinary,'cpu',round(elapsed/1e9,3),flush=True)
    return data

def main():
    f=read(FIXTURE)
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert d==digest(Path(p))
    assert f['search_grammar']==C.GRAMMAR
    for r in f['train']+f['validation']+f['new_transfer']:assert r['encoding']!='C04'
    tr=[shape(r,f) for r in f['train']];va=[shape(r,f) for r in f['validation']]
    learned=C.synthesize(tr);r=learned['recipe'];learned['name']='relation_recipe_'+hashlib.sha256(C.canonical(r).encode()).hexdigest()[:16]
    print('training',len(learned['records']),'admitted',learned['admitted'],'selected',r,'score',learned['score'],flush=True)
    # All admitted recipes receive a post-selection validation comparison;
    # no validation result changes the selected recipe.
    valid=[]
    for q in learned['records']:
        if not q['ok']:continue
        checks=[validate_truth(s,q['recipe']) for s in va]
        valid.append(dict(index=q['index'],checks=checks))
    assert all(not x['mismatches'] for v in valid if v['index']==learned['selected'] for x in v['checks'])
    print('validation',len(valid),'exact',sum(all(not x['mismatches'] for x in z['checks']) for z in valid),flush=True)
    training_checks=[C.verify_profile(C.exact_profile(sh,r)) for sh in tr]
    old=read(OLD);prior=[]
    for row in old['challenge']+old['transfer']:
        prior.append(case(row,f,r,row))
    new=[]
    # Route depends only on scope, not result, or encoding name. Independent
    # terminals use discovered recipe; membership- or ambient-dependent ones
    # use the separately engineered local pattern composition.
    for row in f['new_transfer']:
        sh=shape(row,f);kind='recipe' if sh.independent else 'local'
        new.append(case(row,f,r,kind=kind))
    uns=[]
    for n in f['unsupported']:
        s=Spec(str(path(n)))
        try:sh=C.shape(s.term,s.params,f['assignment_cap']);C.local_terms(sh,f['local_pattern_cap'])
        except C.Unsupported as exc:uns.append(dict(encoding=n,reason=str(exc)));print('abstain',n,str(exc),flush=True)
        else:raise AssertionError('unsupported accepted')
    out=dict(fixture_sha256=digest(FIXTURE),training=learned,training_proofs=training_checks,validation=valid,
             prior=prior,new_transfer=new,unsupported=uns)
    (ROOT/'composition_experiment.json').write_text(json.dumps(out,separators=(',',':')))
    (ROOT/'learned_recipe.json').write_text(json.dumps(dict(name=learned['name'],recipe=r,source_fixture=digest(FIXTURE),selection_query=learned['query'],witness=learned['witness']),indent=2))
if __name__=='__main__':main()
