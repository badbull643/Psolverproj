"""Portable queries, plan audit, distillation audit and independent kernel replay."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from unittest.mock import patch
from psolve import agenda as A,distill as F,planning as B,proofopt as P,terms as T,reasoning as R,obligations as O,synthesis as Y,definitions as D,procedures as V,scoped as SC
from psolve.evaluate import witness_term
def main(path):
    data=json.loads(Path(path).read_text());counts=Counter()
    f=Path('tests/fixtures/v130_symbolic_agenda.json');assert hashlib.sha256(f.read_bytes()).hexdigest()==data['fixture_sha256']
    assert [r['case'] for r in data['cases']]==json.loads(f.read_text())['cases']
    def query(r):
        q=R.decode(r['query']);assert T.evaluate(q,{})==T.fast(q)({})==r['score']
        if r['score'] is not None:
            w=R.decode(r['witness_query']);assert T.evaluate(w,{}) and T.fast(w)({}) and R.same(witness_term(w,{})['witness'],R.decode(r['witness']))
    def proof(a,module=A):
        d,r=a['descriptor'],a['selection']
        with patch.object(A.Agenda,'__init__',side_effect=AssertionError),patch.object(B.Planner,'__init__',side_effect=AssertionError):
            assert B.verify_report(d,r)
        query(r);assert module.select(d,r['objective'])==r
        counts['agenda_queries' if module is A else 'v129_ablation_queries']+=1
        counts['checked_calls']+=len(r['calls'])
        if r['bundle']:
            with patch.object(A.Agenda,'__init__',side_effect=AssertionError),patch.object(B.Planner,'__init__',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError),patch.object(V.Procedure,'expand',side_effect=AssertionError):
                P.verify_bundle(r['bundle']);counts['kernel_DAGs']+=1
        else:counts[r['status']]+=1
    def synth(r,scope=None):
        q=R.decode(r['query']);goal=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
        if not r['program']:assert not T.fast(q)({}) and not T.evaluate(q,{});counts['bounded_synthesis_negatives']+=1;return
        assert T.fast(q)({}) and T.evaluate(q,{}) and R.same(witness_term(q,{})['witness'][0],R.decode(r['path']))
        p=O.Program.from_data(r['program'])
        if goal.kind=='fact':assert R.same(p.run(),goal.target)
        else:assert O.BoundCertificate.from_data(r['certificate']).verify(goal.context,{})
        if scope:SC.verify_snapshot(scope);counts['scoped_snapshots']+=1
        counts['synthesis_queries']+=1
    for row in data['cases']:
        if 'generations' in row:
            promoted=[]
            for a in row['generations']:
                d,r=a['descriptor'],a['selection'];q=F.verify_record(d,r['selected']);query(r);assert F.select(d,r['objective'])==r
                if promoted:assert all(any(v['definition']==promoted[-1].name for v in item['report']['calls']) for item in json.loads(d)['items'])
                promoted.append(q);counts['distilled_definitions']+=1
                for item in json.loads(d)['items']:proof(dict(descriptor=item['descriptor'],selection=item['report']))
                for inv in r['selected']['invocations']:
                    D.verify_invocation(r['selected']['certificate'],inv)
                    with patch.object(V.Procedure,'expand',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError):
                        fs=O.replay(O.context_from_data(inv['context']),[O.Step.from_data(s) for s in inv['steps']])
                    assert R.same(tuple(fs[i] for i in inv['results']),R.decode(inv['outputs']));counts['distillation_invocations']+=1
                synth(a['transfer']);counts['fresh_transfers']+=1
            assert D.Library(tuple(promoted)).to_data()==row['library']==json.loads((Path(path).parent/'distilled_library.json').read_text());continue
        proof(row)
        if 'full' in row:proof(row['full'])
        if 'v129' in row:proof(row['v129'],B)
        for a in row.get('separate',[]):proof(a)
        for a in row.get('synthesis',[]):synth(a['result'],a['scope'])
        if 'ablation' in row:synth(row['ablation'])
    for a in data['bounds']:
        c=O.context_from_data(a['context']);assert a['decision']==(a['oracle'] is not None)
        if a['oracle'] is not None:assert T.fast(c.body)({c.set_name:frozenset(a['oracle'])})
        for ev in a['evidence']:
            if ev.get('plan_actions',0):assert O.BoundCertificate.from_data(ev['certificate']).verify(c,{});counts['ordinary_reducer_certificates']+=1
    print(json.dumps(dict(counts),indent=2))
if __name__=='__main__':main(sys.argv[1])
