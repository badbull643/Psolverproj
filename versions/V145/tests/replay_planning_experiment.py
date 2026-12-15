"""Independent planner evidence: ordinary queries, audited calls, kernel DAGs."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from unittest.mock import patch
from psolve import planning as B,proofopt as P,terms as T,reasoning as R,obligations as O,synthesis as Y,scoped as SC,definitions as D,procedures as V
from psolve.evaluate import witness_term
def main(path):
    d=json.loads(Path(path).read_text());counts=Counter()
    f=Path('tests/fixtures/v129_backward_planning.json')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==d['fixture_sha256']
    assert [r['case'] for r in d['cases']]==json.loads(f.read_text())['cases']
    assert D.Library.from_data(d['library']).to_data()==json.loads((Path(path).parent/'planning_library.json').read_text())
    def selection(desc,r):
        with patch.object(B.Planner,'__init__',side_effect=AssertionError):
            assert B.verify_report(desc,r)
        q=R.decode(r['query']);assert T.evaluate(q,{})==T.fast(q)({})==r['score'];assert B.select(desc,r['objective'])==r
        counts['ordinary_planning_minima']+=1;counts['checked_definition_calls']+=len(r['calls'])
        if r['bundle']:
            w=R.decode(r['witness_query']);assert T.evaluate(w,{}) and T.fast(w)({}) and R.same(witness_term(w,{})['witness'],R.decode(r['witness']))
            with patch.object(B.Planner,'__init__',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError),patch.object(V.Procedure,'expand',side_effect=AssertionError):
                P.verify_bundle(r['bundle'])
                counts['independent_kernel_DAGs']+=1
        else:counts[r['status']]+=1
    def synth(result,scope=None):
        q=R.decode(result['query']);goal=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
        if result['program'] is None:
            assert not T.fast(q)({}) and not T.evaluate(q,{});counts['bounded_forward_negatives']+=1;return
        assert T.evaluate(q,{}) and T.fast(q)({}) and R.same(witness_term(q,{})['witness'][0],R.decode(result['path']))
        p=O.Program.from_data(result['program']);t=p.run()
        if goal.kind=='fact':assert R.same(t,goal.target)
        else:assert O.BoundCertificate.from_data(result['certificate']).verify(goal.context,{})
        if scope is not None:SC.verify_snapshot(scope);counts['scoped_snapshots']+=1
        counts['ordinary_synthesis_queries']+=1
    for row in d['cases']:
        selection(row['descriptor'],row['selection'])
        if 'information' in row:selection(row['descriptor'],row['information'])
        for a in row.get('separate',[]):selection(a['descriptor'],a['selection'])
        if 'unavailable' in row:
            a=row['unavailable'];selection(a['descriptor'],a['selection'])
        for a in row.get('synthesis',[]):synth(a['result'],a['scope'])
        for k in ('forward_one','forward_deeper'):
            if k in row:synth(row[k])
    a=d['direct'];selection(a['descriptor'],a['selection'])
    for a in d['bounds']:
        c=O.context_from_data(a['context']);assert a['decision']==(a['oracle'] is not None)
        if a['oracle'] is not None:assert T.fast(c.body)({c.set_name:frozenset(a['oracle'])})
        for ev in a['evidence']:
            if ev.get('plan_actions',0)>0:
                assert O.BoundCertificate.from_data(ev['certificate']).verify(c,{})
                counts['ordinary_reducer_certificates']+=1
    print(json.dumps(dict(counts),indent=2))
if __name__=='__main__':main(sys.argv[1])
