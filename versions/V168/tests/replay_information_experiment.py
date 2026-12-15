"""Independent replay of exported V123 evidence, without training or discovery."""
import json,sys
from collections import Counter
from psolve import information as I, lemmas as L, reasoning as R, obligations as O, terms as T, synthesis as Y
from psolve.evaluate import witness_term

def replay(path):
    d=json.load(open(path));counts=Counter();lib=L.Library.from_data(d['catalog'])
    for l in lib.lemmas:assert l.certificate.verify(l.premises,l.conclusion,True);counts['certified_lemmas']+=1
    def program(p):
        r=O.Program.from_data(p);out=r.run();counts['program_occurrences']+=1;return out
    def query(q,expected):
        q=R.decode(q);assert T.evaluate(q,{})==expected;assert T.fast(q)({})==expected;counts['ordinary_queries']+=1
    def synthesis(result):
        q=R.decode(result['query'])
        if result['program'] is not None:
            out=program(result['program']);assert T.evaluate(q,{});assert T.fast(q)({})
            a=witness_term(q,{});assert a['value'];assert a['witness'][0]==R.decode(result['path'])
            counts['synthesis_witness_queries']+=1
            # Parse the portable goal rather than infer meaning from display.
            goal=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
            if goal.kind=='fact':assert R.same(out,goal.target)
            if result['certificate']:
                c=O.BoundCertificate.from_data(result['certificate']);assert c.verify(goal.context,{})
                counts['bound_certificates']+=1
        elif result['status']=='no_program_within_depth':
            assert not T.evaluate(q,{});assert not T.fast(q)({});counts['bounded_negative_queries']+=1
    def snapshot(s):
        r=I.verify_snapshot(s);counts['information_snapshots']+=1
        counts['typed_fact_occurrences']+=r['typed_facts'];counts['fact_class_occurrences']+=r['fact_classes'];counts['union_occurrences']+=r['unions'];counts['shared_proof_steps']+=r['proof_steps']
    for p in d['structured_training']['observations']:program(p)
    for r in d['feedback']['observations']:synthesis(r)
    for r in d['comparisons']:
        for key in ('structural','v122','v123'):synthesis(r[key]['result'])
        ix=r['index'];snapshot(ix['snapshot'])
        rows=R.decode(ix['rows']);query(ix['query'],frozenset(rows));query(ix['minimum_query'],ix['minimum'])
        w=R.decode(ix['minimum_witness_query']);assert T.evaluate(w,{}) and T.fast(w)({})
        answer=witness_term(w,{});assert answer['value'];assert answer['witness']==R.decode(ix['minimum_witness']);counts['minimum_witness_queries']+=1
        for row,a in zip(rows,ix['actions']):
            assert row[3]==O.key(program(a['program']))
            assert row[4]==len(a['program']['steps'])
    for v in d['ablations'].values():synthesis(v['result'])
    for r in d['transfer']:synthesis(r['solve']['result'])
    for r in d['guards']:
        snapshot(r['snapshot']);query(r['query'],frozenset(R.decode(r['rows'])));query(r['minimum_query'],r['minimum_missing'])
        for route in r['routes']:
            for p in route['premises']:
                if p.get('program') is not None:assert R.same(program(p['program']),R.decode(p['premise']))
        for k in ('goal','subgoal','after'):
            if k in r:synthesis(r[k]['result'])
    for r in d['bounds']:
        for k in ('structural','v122','v123'):synthesis(r[k]['result'])
        for e in r['evidence']:
            if e.get('certificate'):
                c=O.BoundCertificate.from_data(e['certificate']);assert c.verify(c.program.obligation,{})
                counts['bound_certificates']+=1
    print(json.dumps(dict(counts),indent=2))

if __name__=='__main__':replay(sys.argv[1])
