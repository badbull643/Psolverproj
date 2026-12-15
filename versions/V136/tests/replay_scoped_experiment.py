"""Independently replay V124 evidence and portable ordinary queries."""
from pathlib import Path
from collections import Counter
import hashlib,json,sys
from psolve import scoped as C,terms as T,reasoning as R,obligations as O,synthesis as Y
from psolve.evaluate import witness_term

def main(filename):
    data=json.load(open(filename));counts=Counter()
    fixture=Path('tests/fixtures/v124_scoped_evaluation.json')
    assert hashlib.sha256(fixture.read_bytes()).hexdigest()==data['fixture_sha256']
    assert [r['case'] for r in data['fixture']]==json.load(open(fixture))['cases']
    def prog(p):
        p=O.Program.from_data(p);out=p.run();counts['program_occurrences']+=1;return out
    def snap(s):
        r=C.verify_snapshot(s);counts['snapshots']+=1;counts['visible_fact_occurrences']+=r['visible_facts'];counts['union_occurrences']+=r['unions'];counts['stored_step_occurrences']+=r['proof_steps']
    def query(r):
        q=R.decode(r['query']);v=R.decode(r['value']);assert T.fast(q)({})==T.evaluate(q,{})==v;counts['ordinary_scoped_queries']+=1
    def solve(r):
        q=R.decode(r['query']);g=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
        if r['program']:
            out=prog(r['program']);assert T.fast(q)({}) and T.evaluate(q,{})
            answer=witness_term(q,{});assert answer['value'] and answer['witness'][0]==R.decode(r['path'])
            counts['positive_synthesis_queries']+=1
            if g.kind=='fact':assert R.same(out,g.target)
            else:
                c=O.BoundCertificate.from_data(r['certificate']);assert c.verify(g.context,{});counts['bound_certificate_occurrences']+=1
        else:
            assert r['status']=='no_program_within_depth'
            assert not T.evaluate(q,{}) and not T.fast(q)({});counts['bounded_negative_queries']+=1
    for r in data['fixture']:
        for k in ('v123','v124'):solve(r[k]['result'])
        if 'snapshot' in r:snap(r['snapshot'])
    carry=data['carry_forward'];context=O.context_from_data(carry['context']);targets=R.decode(carry['targets'])
    for k in ('v123','v124'):
        row=carry[k];assert R.same(prog(row['program']),targets[-1])
        grammar=Y.Grammar.from_data(row['grammar']);state=Y.replay_path(context,R.decode(row['path']),grammar)
        assert all(R.same(a,b) for a,b in zip(state.facts[-len(targets):],targets))
        for x in row['snapshots']:
            snap(x['snapshot']);query(x['facts_query']);query(x['open_query'])
            st=Y.replay_path(context,R.decode(x['path']),grammar)
            # Structural replays and independently checked scope evidence must
            # agree on visible facts and their dependency rows.
            assert st.scope.snapshot()['rows']==x['snapshot']['rows']
    branch=data['branch']
    for k in ('root','left','right'):snap(branch[k])
    query(branch['left_query']);query(branch['right_query'])
    for k in ('left','right'):snap(data['distinct_histories'][k])
    for row in data['routes']:
        snap(row['snapshot']);query(row['route_query']);query(row['minimum_missing']);query(row['action_query'])
        for route in row['routes']:
            for p in route['premises']:
                if p.get('program'):assert R.same(prog(p['program']),R.decode(p['premise']))
    for row in data['bounds']:
        solve(row['solve']['result'])
        for e in row['evidence']:
            if e.get('certificate'):
                c=O.BoundCertificate.from_data(e['certificate']);assert c.verify(c.program.obligation,{})
                counts['bound_certificate_occurrences']+=1
    print(json.dumps(dict(counts),indent=2))

if __name__=='__main__':main(sys.argv[1])
