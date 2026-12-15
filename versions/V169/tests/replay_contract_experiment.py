"""Replay stored selections and independently check their concrete kernel proofs."""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
from unittest.mock import patch
from psolve import contracts as C,definitions as D,procedures as V,terms as T,reasoning as R,obligations as O,synthesis as Y,scoped as SC
from psolve.evaluate import witness_term
from psolve import termops as TO
def main(path):
    data=json.loads(Path(path).read_text());counts=Counter()
    f=Path('tests/fixtures/v128_contract_discovery.json')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==data['fixture_sha256']
    assert [r['case'] for r in data['cases']]==json.loads(f.read_text())['cases']
    assert D.Library.from_data(data['library']).to_data()==json.loads((Path(path).parent/'contract_library.json').read_text())
    def kernel(ctx,steps,results,outputs):
        with patch.object(V.Procedure,'expand',side_effect=AssertionError),patch.object(D,'certify',side_effect=AssertionError):
            facts=O.replay(ctx,[O.Step.from_data(s) for s in steps])
        assert R.same(tuple(facts[i] for i in results),outputs);counts['kernel_DAGs']+=1
    def invocation(cert,inv):
        D.verify_invocation(cert,inv)
        kernel(O.context_from_data(inv['context']),inv['steps'],inv['results'],R.decode(inv['outputs']))
    def selection(d,r):
        q=R.decode(r['query']);assert T.evaluate(q,{})==T.fast(q)({})==r['score']
        assert C.select(d,r['objective'],r['max_missing'])==r;counts['ordinary_contract_queries']+=1
        if r['selected'] is None:counts[r['status']]+=1;return
        w=R.decode(r['witness_query']);assert T.evaluate(w,{}) and T.fast(w)({}) and R.same(witness_term(w,{})['witness'],R.decode(r['witness']))
        rec=r['selected']
        with patch.object(D.DefinitionSpace,'__init__',side_effect=AssertionError),patch.object(C.ContractSpace,'__init__',side_effect=AssertionError):
            C.verify_record(rec)
        counts['contract_records']+=1
        for e in rec['examples']:
            invocation(rec['certificate'],e['invocation']);counts['conditional_examples' if R.decode(e['missing']) else 'unconditional_examples']+=1
    for row in data['cases']:
        d=row['descriptor'];r=row['selection'];selection(d,r)
        for n in ('shortest','unconditional'):
            if n in row:selection(d,row[n])
        if 'transfer' in row:
            a=row['transfer'];invocation(a['certificate'],a['invocation']);counts['transfer_DAGs']+=1
        if 'rejection' in row:
            a=row['rejection'];assert D.dispatch([r['selected']['certificate']],O.context_from_data(a['context']),tuple(a['indices']))['status']==a['status'];counts['guard_rejections']+=1
        for tag in ('discharged','unresolved'):
            if tag not in row:continue
            a=row[tag];e=C.Example.from_data(a['example']);res=a['result']
            assert C.discharge(r['selected']['certificate'],e.context,e.outputs,tuple(a['known']))==res
            if res['status']=='proved':kernel(e.context,res['steps'],res['results'],e.outputs)
            counts[res['status']]+=1
        if 'synthesis' in row:
            s=row['synthesis'];a=s['result'];q=R.decode(a['query']);g=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
            assert T.evaluate(q,{}) and T.fast(q)({}) and R.same(witness_term(q,{})['witness'][0],R.decode(a['path']))
            assert R.same(O.Program.from_data(a['program']).run(),g.target);SC.verify_snapshot(s['scope']);counts['ordinary_synthesis_queries']+=1
    upper=data['upper_bound'];selection(upper['descriptor'],upper['selection'])
    for a in upper['bounds']:
        ctx=O.context_from_data(a['context']);assert a['decision']==(a['oracle'] is not None)
        if a['oracle'] is not None:assert T.fast(ctx.body)({ctx.set_name:frozenset(a['oracle'])})
        for ev in a['evidence']:
            if ev.get('definition_actions',0)>0:
                assert O.BoundCertificate.from_data(ev['certificate']).verify(ctx,{})
                counts['set_reducer_definition_certificates']+=1
    print(json.dumps(dict(counts),indent=2))
if __name__=='__main__':main(sys.argv[1])
