"""Two-round curriculum. Validation selection precedes construction of holdout."""
import json,hashlib
from pathlib import Path
from psolve import curriculum as U,definitions as D,reasoning as R,synthesis as Y
from test_curriculum import run1,run2,round1_transfer,round2_transfer,round2_inputs,grammar
ROOT=Path('runs/v131_development')
def main():
    f=Path('tests/fixtures/v131_learning_curriculum.json');digest=hashlib.sha256(f.read_bytes()).hexdigest();assert digest==(ROOT/'evaluation_freeze.txt').read_text().split()[0]
    specs=json.loads(f.read_text())['rounds'];r1=run1();r2=run2(r1);rows=[]
    for spec,r,make_test in zip(specs,(r1,r2),(round1_transfer,round2_transfer)):
        assert spec['train']==[t['name'] for t in r['train']] and spec['validation']==[t['name'] for t in r['validation']]
        lib=U.verify_round(r);e=spec['expected'];p=r['portfolio']
        assert p['records'][0]['metrics']['covered']==e['baseline_coverage'];assert p['selected']['metrics']['covered']==e['selected_coverage'] and len(lib.definitions)==e['selected_size']
        if 'interior_fragment_steps' in e:
            fr=r['mining']['fragments'];selected={q.name for q in lib.definitions}
            assert any(c['definition']['name'] in selected and c['definition']['certificate']['costs']['steps']==e['interior_fragment_steps'] and any(all(fr[i]['interior'] for i in a['fragments']) for a in c['evidence']) for c in r['mining']['candidates'])
        if e.get('previous_definition_used'):
            prev={d.name for d in D.Library.from_data(r1['promoted']).definitions}
            assert all(any(c['definition'] in prev for c in a['report']['calls']) for a in r['sources'])
        tasks=make_test();assert spec['transfer']==[t.name for t in tasks]
        t=U.transfer(r,tasks);assert t['promoted_metrics']['covered']==e['selected_coverage'] and t['promoted_metrics']['negative_proofs']==0
        assert sum(a['report']['bundle'] is not None for a in t['agenda'])==e['selected_coverage']
        rows.append(dict(spec=spec,round=r,transfer=t))
    previous=D.Library.from_data(r1['promoted']);train,_,g=round2_inputs(previous);base=grammar((g.definitions[0],),rules=())
    ablation=[U.prove(t,base) for t in train];assert all(a['report']['bundle'] is None for a in ablation)
    lib=D.Library(tuple(d for r in (r1,r2) for d in D.Library.from_data(r['promoted']).definitions))
    (ROOT/'curriculum_library.json').write_text(json.dumps(lib.to_data(),indent=2))
    old=D.Library.from_data(json.loads(Path('runs/v128_development/combined_definition_library.json').read_text()))
    combined=D.Library(tuple({d.name:d for d in (*old.definitions,*lib.definitions)}.values()))
    (ROOT/'combined_definition_library.json').write_text(json.dumps(combined.to_data(),indent=2))
    print(json.dumps(dict(fixture_sha256=digest,rounds=rows,prior_library_ablation=ablation,library=lib.to_data()),indent=2))
if __name__=='__main__':main()
