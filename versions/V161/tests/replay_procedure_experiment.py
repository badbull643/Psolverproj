"""Replay definitions, applicability/minimum queries, and concrete proof evidence."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from unittest.mock import patch
from psolve import procedures as V, proofopt as P, reasoning as R,terms as T,obligations as O,synthesis as Y
from psolve.evaluate import witness_term

def main(filename):
    d=json.load(open(filename));counts=Counter()
    f=Path('tests/fixtures/v126_procedure_transfer.json')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==d['fixture_sha256']
    assert [row['case'] for row in d['cases']]==json.load(open(f))['cases']
    library=V.Library.from_data(d['library']);lookup={p.name:p for p in library.procedures}
    assert library.to_data()==json.load(open(Path(filename).parent/'procedure_library.json'))
    def proof(data):
        p=O.Program.from_data(data);result=p.run();counts['kernel_programs']+=1;return result
    def result(data):
        q=R.decode(data['query']);g=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
        yes=data['program'] is not None
        assert T.fast(q)({})==T.evaluate(q,{})==yes
        if yes:
            out=proof(data['program']);w=witness_term(q,{})
            assert w['value'] and R.same(w['witness'][0],R.decode(data['path']))
            if g.kind=='fact':assert R.same(out,g.target)
            else:assert O.BoundCertificate.from_data(data['certificate']).verify(g.context,{});counts['bound_certificates']+=1
            counts['positive_synthesis_queries']+=1
        else:
            assert data['status']=='no_program_within_depth';counts['bounded_nonconstructions']+=1
    def optimization(report):
        p=V.Procedure.from_data(report['source']);r=V.Procedure.from_data(report['selected'])
        q=R.decode(report['minimum_query']);w=R.decode(report['witness_query']);answer=witness_term(w,{})
        assert T.fast(q)({})==T.evaluate(q,{})==len(r.code)==report['minimum']
        assert T.fast(w)({}) and T.evaluate(w,{}) and R.same(answer['witness'],R.decode(report['witness']))
        assert V.from_json(answer['witness'][1]).to_data()==r.to_data()
        assert V.optimize(p)[0].to_data()==r.to_data();counts['structural_minima']+=1
        return r
    # Source evidence reconstructs definitions, never using transfer targets.
    for name,data in d['source_programs'].items():
        proof(data);p,_=V.from_program(O.Program.from_data(data));assert p.name in lookup;counts['abstracted_sources']+=1
    learner=V.Learner();learner.observe(O.Program.from_data(d['source_programs']['mixed']));learner.observe(O.Program.from_data(d['learner_second']))
    assert learner.promote().to_data()==d['promoted'];counts['promoted_reusable_definitions']+=len(d['promoted']['procedures'])
    P.verify_bundle(d['joint_source']);p,_=V.from_bundle(d['joint_source']);assert p.name in lookup;counts['optimized_joint_sources']+=1
    comp=d['composition_source'];result(comp['synthesis']);p=optimization(comp['optimization'])
    assert p.to_data()==comp['definition'] and p.name in lookup
    source=O.Program.from_data(comp['synthesis']['program']);raw,ix=V.from_program(source)
    assert raw.to_data()==comp['optimization']['source'] and list(ix)==comp['inputs']
    assert all(a[0] in {x.name for x in V.Library.from_data(d['composition_components']).procedures} for a in R.decode(comp['synthesis']['path']))
    optimization(d['manual_optimization'])
    for row in d['cases']:
        c=O.context_from_data(row['context']);p=lookup[row['procedure']]
        env={'context_data':V.canonical(c.to_data())};q=R.decode(row['query']);bindings=R.decode(row['bindings'])
        assert R.same(q,p.applicability())
        assert T.fast(q)(env)==T.evaluate(q,env)==frozenset(bindings)
        counts['applicability_queries']+=1
        if 'joint' not in row:
            assert not bindings;counts['rejected_bindings_cases']+=1;continue
        a=row['joint'];ss=tuple(O.Step.from_data(st) for st in a['steps']);facts=O.replay(c,ss)
        assert R.same(tuple(facts[i] for i in a['results']),R.decode(a['outputs']))
        assert all(R.same(a,b) for a,b in zip(p.expand(c,bindings[0])[2],facts))
        counts['joint_transfer_DAGs']+=1
        for i in a['results']:
            # Kernel certificate replay does not depend on procedural search.
            with patch.object(V.Procedure,'expand',side_effect=AssertionError('kernel must not invoke procedure execution')):
                proof(O.Program(c,ss,i).to_data())
        if 'raw' in row:
            raw=row['raw'];rs=tuple(O.Step.from_data(st) for st in raw['steps']);facts=O.replay(c,rs)
            assert R.same(tuple(facts[i] for i in raw['results']),R.decode(a['outputs']))
        for r in row['syntheses']:
            for k in ('new','baseline_one','baseline_deeper'):result(r[k])
    for b in d['bounds']:
        c=O.context_from_data(b['context']);found=False
        for e in b['evidence']:
            if e.get('certificate'):
                cert=O.BoundCertificate.from_data(e['certificate']);assert cert.verify(c,{})
                counts['bound_certificates']+=1
                found|=e.get('procedure_actions',0)>0
        assert found
        if b['oracle'] is not None:assert T.fast(c.body)({c.set_name:frozenset(b['oracle'])}) and b['decision']
        else:assert not b['decision'] and any(e.get('certificate') and e['certificate']['limit']==11 for e in b['evidence'])
        counts['ordinary_reducer_controls']+=1
    print(json.dumps(dict(counts),indent=2))
if __name__=='__main__':main(sys.argv[1])
