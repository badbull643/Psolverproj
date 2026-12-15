"""Replay abstract contracts, ordinary definition-domain queries and kernel proofs."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from unittest.mock import patch
from psolve import definitions as D,procedures as V,terms as T,reasoning as R,obligations as O,synthesis as Y,scoped as C
from psolve.evaluate import witness_term

def main(path):
    d=json.loads(Path(path).read_text());counts=Counter()
    f=Path('tests/fixtures/v127_definition_contracts.json')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==d['fixture_sha256']
    assert [r['case'] for r in d['cases']]==json.loads(f.read_text())['cases']
    lib=D.Library.from_data(d['library']);assert lib.to_data()==json.loads((Path(path).parent/'definition_library.json').read_text())
    def cert(c):
        with patch.object(D.DefinitionSpace,'__init__',side_effect=AssertionError('certificate replay must not search definitions')):
            D.verify_certificate(c)
        counts['abstract_certificates']+=1
    def selection(r,data):
        q=R.decode(r['query']);assert T.evaluate(q,{})==T.fast(q)({})==r['score']
        assert D.select(data,r['objective'],r['min_coverage'],r['available'])==r
        counts['definition_optimization_queries']+=1
        if r['selected'] is None:
            assert r['status'] in ('unresolved_budget','no_definition_in_grammar');counts[r['status']]+=1;return
        w=R.decode(r['witness_query']);assert T.evaluate(w,{}) and T.fast(w)({})
        assert witness_term(w,{})['witness']==R.decode(r['witness'])
        for c in r['certificates']:cert(c)
        counts['definition_witnesses']+=1
    def invocation(a):
        cert(a['certificate']);i=a['invocation'];D.verify_invocation(a['certificate'],i)
        # The actual proof kernel only consumes the concrete root context and
        # primitive steps, not contract matching, definition search or expansion.
        ctx=O.context_from_data(i['context']);ss=tuple(O.Step.from_data(s) for s in i['steps'])
        with patch.object(V.Procedure,'expand',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError):
            facts=O.replay(ctx,ss)
        assert R.same(tuple(facts[j] for j in i['results']),R.decode(i['outputs']))
        counts['concrete_DAGs']+=1
    def synth(s):
        r=s['result'];q=R.decode(r['query']);g=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
        assert T.evaluate(q,{}) and T.fast(q)({}) and witness_term(q,{})['witness'][0]==R.decode(r['path'])
        assert R.same(O.Program.from_data(r['program']).run(),g.target);C.verify_snapshot(s['scope'])
        counts['ordinary_synthesis_queries']+=1;counts['scoped_snapshots']+=1
    for row in d['cases']:
        data=row['descriptor'];selection(row['selection'],data)
        for k in ('information','work','restricted','unavailable','coverage','full'):
            if k in row:selection(row[k],data)
        if 'equivalence' in row:
            a,b=row['equivalence']['left'],row['equivalence']['right'];cert(a);cert(b)
            assert a['contract']==b['contract'];counts['common_contract_equivalences']+=1
        if 'projection' in row:
            p=row['projection'];invocation(dict(certificate=p['certificate'],invocation=p['invocation']))
            assert D.project(D.Contract.from_data(row['work']['certificates'][0]['contract']),V.Procedure.from_data(row['work']['selected']))==(tuple(p['kept']),p['certificate'])
            counts['projected_contracts']+=1
        if 'portfolio' in row:
            p=row['portfolio'];q=R.decode(p['query']);assert R.same(T.evaluate(q,{}),R.decode(p['score'])) and R.same(T.fast(q)({}),R.decode(p['score']))
            w=R.decode(p['witness_query']);assert T.evaluate(w,{}) and T.fast(w)({});assert R.same(witness_term(w,{})['witness'],R.decode(p['witness']))
            assert D.portfolio(data)==p;counts['portfolio_minima']+=1
            for c in p['certificates']:cert(c)
        if 'transfer' in row:invocation(row['transfer'])
        for a in row.get('dispatches',[]):invocation(a)
        if 'missing_sorts' in row:
            b=row['missing_sorts'];assert D.dispatch(row['selection']['certificates'],O.context_from_data(b['context']),tuple(b['indices']))['status']==b['status']
            counts['guard_rejections']+=1
        for s in row.get('syntheses',[]):synth(s)
    for r in d['imported_schema_controls']:
        selection(r['report'],r['descriptor'])
        if 'transfer' in r:invocation(r['transfer'])
    ext=d['additional_guarded_portfolio'];p=ext['portfolio'];assert D.portfolio(ext['descriptor'])==p
    q=R.decode(p['query']);w=R.decode(p['witness_query'])
    assert R.same(T.evaluate(q,{}),R.decode(p['score'])) and R.same(T.fast(q)({}),R.decode(p['score']))
    assert T.evaluate(w,{}) and T.fast(w)({}) and R.same(witness_term(w,{})['witness'],R.decode(p['witness']))
    counts['portfolio_minima']+=1
    for c in p['certificates']:cert(c)
    for a in ext['dispatches']:invocation(a)
    print(json.dumps(dict(counts),indent=2))
if __name__=='__main__':main(sys.argv[1])
