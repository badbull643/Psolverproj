"""Reconstruct cuts, replay certifications, verify portfolio and holdout."""
import json,sys,hashlib
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from psolve import curriculum as U,agenda as A,planning as B,definitions as D,procedures as V,proofopt as P,synthesis as Y,terms as T,reasoning as R,obligations as O
from psolve.evaluate import witness_term
def main(path):
    x=json.loads(Path(path).read_text());counts=Counter()
    f=Path('tests/fixtures/v131_learning_curriculum.json');assert hashlib.sha256(f.read_bytes()).hexdigest()==x['fixture_sha256']
    assert [r['spec'] for r in x['rounds']]==json.loads(f.read_text())['rounds']
    promoted=[]
    def source(a):
        U.verify_source(a);r=a['report'];d=a['descriptor'];q=R.decode(r['query'])
        assert T.evaluate(q,{})==T.fast(q)({})==r['score'] and A.select(d,r['objective'])==r
        counts['agenda_queries']+=1
        if r['bundle']:
            with patch.object(A.Agenda,'__init__',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError),patch.object(V.Procedure,'expand',side_effect=AssertionError):
                P.verify_bundle(r['bundle']);counts['kernel_DAGs']+=1
        else:counts[r['status']]+=1
    for row in x['rounds']:
        r=row['round'];t=row['transfer'];spec=row['spec']
        # No miner is invoked in the proof/certificate/selection audit.
        with patch.object(U.Miner,'__init__',side_effect=AssertionError):
            lib=U.verify_round(r)
        counts['rounds']+=1
        for a in r['sources']:source(a)
        for fr in r['mining']['fragments']:
            assert O.Program.from_data(fr['program']).run() is not None;counts['fragment_proofs']+=1
        for c in r['mining']['candidates']:
            D.GuardedDefinition.from_data(c['definition']);counts['candidate_definitions']+=1
            for e in c['evidence']:
                rec=e['record']
                for inv in rec['invocations']:
                    D.verify_invocation(rec['certificate'],inv);counts['source_invocations']+=1
        p=r['portfolio'];d=r['portfolio_descriptor'];q=R.decode(p['query']);w=R.decode(p['witness_query'])
        assert R.same(T.evaluate(q,{}),R.decode(p['score'])) and R.same(T.fast(q)({}),R.decode(p['score']))
        assert T.evaluate(w,{}) and T.fast(w)({}) and R.same(witness_term(w,{})['witness'],R.decode(p['witness']))
        counts['portfolio_minima']+=1;counts['evaluated_portfolios']+=len(p['records'])
        counts['validation_evaluations']+=sum(len(v['evaluations']) for v in p['records'])
        counts['validation_proofs']+=sum(e['cost'] is not None for v in p['records'] for e in v['evaluations'])
        if promoted:
            names={d.name for d in promoted}
            assert all(any(a['definition'] in names for a in src['report']['calls']) for src in r['sources']);counts['recursive_learning_rounds']+=1
        promoted.extend(lib.definitions);counts['promoted_definitions']+=len(lib.definitions)
        tasks=tuple(U.Task.from_data(a) for a in t['tasks']);g=Y.Grammar.from_data(r['grammar']);limits=U.Limits(**r['limits'])
        U.partitions(tuple(U.Task.from_data(a) for a in r['train']),tuple(U.Task.from_data(a) for a in r['validation']),tasks)
        for k,g0 in (('baseline',g),('promoted',U.with_definitions(g,lib.definitions))):
            for task,e in zip(tasks,t[k]):U.verify_evaluation(task,g0,limits,e)
            assert U.metrics(t[k],lib.definitions if k=='promoted' else ())==t[k+'_metrics']
        assert U.transfer(r,tasks)==t
        for a in (*t['agenda_baseline'],*t['agenda']):source(a)
        from dataclasses import replace
        deeper=replace(limits,validation_depth=max(6,limits.validation_depth),validation_states=max(512,limits.validation_states))
        for task,e in zip((q for q in tasks if q.positive),t['deeper_baseline']):
            U.verify_evaluation(task,g,deeper,e);counts['deeper_forward_controls']+=1
        counts['fresh_positive_transfers']+=t['promoted_metrics']['covered']
        counts['fresh_negative_controls']+=sum(not task.positive for task in tasks)
    for a in x['prior_library_ablation']:source(a);assert a['report']['bundle'] is None;counts['prior_library_ablations']+=1
    assert D.Library(tuple(promoted)).to_data()==x['library']==json.loads((Path(path).parent/'curriculum_library.json').read_text())
    print(json.dumps(dict(counts),indent=2))
if __name__=='__main__':main(sys.argv[1])
