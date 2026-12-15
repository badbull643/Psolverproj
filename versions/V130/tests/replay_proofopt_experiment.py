"""Independent kernel and ordinary term replay of V125 evidence."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from psolve import proofopt as P,scoped as C,reasoning as R,terms as T,obligations as O,synthesis as Y
from psolve.evaluate import witness_term

def main(path):
    d=json.load(open(path));counts=Counter()
    fixture=Path('tests/fixtures/v125_optimization_cases.json')
    assert hashlib.sha256(fixture.read_bytes()).hexdigest()==d['fixture_sha256']
    assert [r['case'] for r in d['fixed']]==json.load(open(fixture))['cases']
    def snap(s):
        C.verify_snapshot(s);counts['snapshots']+=1
    def proof(p):
        p=O.Program.from_data(p);v=p.run();counts['program_occurrences']+=1;return v
    def report(r):
        q=R.decode(r['minimum_query'])
        assert T.evaluate(q,{})==T.fast(q)({})==r['score'];counts['minimum_queries']+=1
        if r['bundle']:
            P.verify_bundle(r['bundle']);counts['joint_certificates']+=1
            w=R.decode(r['witness_query']);assert T.evaluate(w,{}) and T.fast(w)({})
            answer=witness_term(w,{});assert answer['value'] and answer['witness']==R.decode(r['witness'])
            assert r['bundle']['costs'][r['objective']]==r['score'];counts['minimum_witnesses']+=1
        else:assert r['score'] is None
    def solve(r):
        q=R.decode(r['query']);g=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
        if r['program']:
            out=proof(r['program'])
            assert T.evaluate(q,{}) and T.fast(q)({})
            ans=witness_term(q,{});assert ans['value'] and ans['witness'][0]==R.decode(r['path'])
            counts['positive_synthesis_queries']+=1
            if g.kind=='fact':assert R.same(out,g.target)
            else:
                assert O.BoundCertificate.from_data(r['certificate']).verify(g.context,{})
                counts['bound_certificates']+=1
        else:
            assert r['status']=='no_program_within_depth'
            assert not T.evaluate(q,{}) and not T.fast(q)({});counts['bounded_negative_queries']+=1
    for row in d['fixed']:
        context,_,_=P.decode_archive(row['archive']);counts['verified_archives']+=1
        if 'snapshot' in row:
            snap(row['snapshot'])
            st=Y.replay_path(context,R.decode(row['path']),Y.Grammar.from_data(row['grammar']))
            assert st.scope.snapshot()==row['snapshot']
        for x in row['objectives'].values():
            report(x['report'])
            for i,p in enumerate(x['projections']):
                proof(p['program'])
                keep,expected=P.project_context(x['report']['bundle'],i)
                assert list(keep)==p['kept'] and expected.to_data()==p['program'];counts['projected_proofs']+=1
        for r in row.get('filtered',[]):report(r['report'])
        for r in row.get('independent',[]):report(r)
        if 'limited' in row:report(row['limited'])
    r=d['late_retention'];snap(r['before']);snap(r['after']);proof(r['baseline']);proof(r['integrated']);report(r['optimized'])
    for row in d['inherited']:
        for k in ('v124','v125'):solve(row[k]['result'])
    for row in d['bounds']:
        solve(row['solve']['result'])
        for e in row['evidence']:
            if e.get('certificate'):
                c=O.BoundCertificate.from_data(e['certificate']);assert c.verify(c.program.obligation,{})
                counts['bound_certificates']+=1
    print(json.dumps(dict(counts),indent=2))
if __name__=='__main__':main(sys.argv[1])
