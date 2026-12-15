"""Independent archive replay plus deterministic ordinary-query reproduction."""
import json,sys,hashlib
from pathlib import Path
from psolve import agenda as A,agenda_curriculum as C,curriculum as U,reasoning as R,terms as T,proofopt as P,definitions as D,synthesis as Y
from dispatch_experiment import FIXTURE,stress_defs,stress_tasks
from test_agenda import case,grammar
from dataclasses import replace
def main(file):
    x=json.loads(Path(file).read_text());assert x['fixture_sha256']==hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    fixture=json.loads(FIXTURE.read_text());src=json.loads(Path(fixture['curriculum_source']).read_text())
    totals=dict(rounds=0,portfolios=0,portfolio_evaluations=0,paired_queries=0,positive_bundles=0,negative_controls=0,agenda_selected=0)
    def replay(row,task=None):
        d=row['descriptor'];r=row['report'];assert A.verify_report(d,r)
        assert C.canonical(A.select(d))==C.canonical(r)
        q=R.decode(r['query']);assert R.same(T.fast(q)({}),r['score'])
        if r['bundle'] is not None:P.verify_bundle(r['bundle']);totals['positive_bundles']+=1
        if task is not None and not task.positive:
            assert r['bundle'] is None;totals['negative_controls']+=1
        totals['paired_queries']+=1
    for index,row in enumerate(x['rounds']):
        r=src['rounds'][index]['round'];old=Y.Grammar.from_data(r['grammar'])
        d,g,defs,tasks,limits=C.decode(row['portfolio_descriptor'])
        assert d['validation']==r['validation'];assert d['definitions']==[a['definition'] for a in r['mining']['candidates']]
        assert g.without('context_dispatch').to_data()==old.to_data()
        assert C.verify(row['portfolio_descriptor'],row['portfolio'],reproduce=True)
        q=R.decode(row['portfolio']['query']);assert R.same(T.fast(q)({}),T.evaluate(q,{}))
        totals['rounds']+=1;totals['portfolios']+=len(row['portfolio']['records']);totals['portfolio_evaluations']+=sum(len(p['evaluations']) for p in row['portfolio']['records'])
        chosen=row['portfolio']['selected'];selected=D.Library(tuple(defs[i] for i in chosen['indices']) if chosen else ())
        assert selected.to_data()==row['agenda_selected'];assert row['forward_selected']==r['promoted'];totals['agenda_selected']+=len(selected.definitions)
        fresh=tuple(U.Task.from_data(z) for z in src['rounds'][index]['transfer']['tasks'])
        U.partitions(tuple(U.Task.from_data(z) for z in r['train']),tasks,fresh)
        assert len(fresh)==len(row['transfer'])
        for t,rec in zip(fresh,row['transfer']):
            assert rec['name']==t.name
            for label,lib in [('baseline',()),('learned',D.Library.from_data(r['promoted']).definitions)]:
                assert rec[label]['task']==t.to_data()
                for j,e in enumerate(rec[label]['modes']):
                    expected=A.descriptor(t.context,(t.target,),replace(U.with_definitions(old,lib),context_dispatch=bool(j)),limits)
                    assert e['descriptor']==expected;replay(e,t)
            e=rec['agenda_selected'];assert e['descriptor']==A.descriptor(t.context,(t.target,),U.with_definitions(g,selected.definitions),limits);replay(e,t)
    assert [z['name'] for z in x['controls']]==fixture['agenda_controls']
    limits=A.Limits(**fixture['limits'])
    for rec in x['controls']:
        c,ts,g=case(rec['name']);lim=A.Limits(trials=1) if rec['name']=='budget' else limits
        for j,e in enumerate(rec['modes']):
            assert e['descriptor']==A.descriptor(c,ts,replace(g,context_dispatch=bool(j)),lim);replay(e)
    expected=[(n,t) for n in fixture['stress']['definition_counts'] for t in stress_tasks(n)]
    assert len(expected)==len(x['stress'])
    for rec,(n,task) in zip(x['stress'],expected):
        assert rec['distractors']==n and rec['task']==task.to_data();g=grammar(stress_defs(n),rules=())
        for j,e in enumerate(rec['modes']):
            assert e['descriptor']==A.descriptor(task.context,(task.target,),replace(g,context_dispatch=bool(j)),limits);replay(e,task)
    print(json.dumps(totals,indent=2))
if __name__=='__main__':main(sys.argv[1])
