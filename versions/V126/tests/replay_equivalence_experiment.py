"""Independently replay saved proof, cost and counterexample evidence."""
import json,sys
from psolve import equivalence as E,obligations as O,terms as T,reasoning as R,synthesis as Y
from psolve.evaluate import witness_term

def main(path):
    with open(path) as f:data=json.load(f)
    lib=E.Library.from_data(data['catalog'])
    counts=dict(schemes=len(lib.schemes),proofs=0,synthesis_queries=0,minimum_queries=0,representation_witnesses=0,bound_certificates=0,counterexamples=0)
    def visit(x):
        if isinstance(x,dict):
            if set(('obligation','steps','result'))<=set(x):
                p=O.Program.from_data(x);p.run();counts['proofs']+=1;return
            if set(('program','environment','limit','arithmetic'))<=set(x):
                assert O.BoundCertificate.from_data(x).verify();counts['bound_certificates']+=1
            if x.get('status') in ('proved_fact','proved_bound') and x.get('program') is not None:
                p=O.Program.from_data(x['program']);actual=p.run();q=R.decode(x['query'])
                goal=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
                if goal.kind=='fact': assert R.same(actual,goal.target)
                else: assert O.BoundCertificate.from_data(x['certificate']).verify(goal.context,{})
                assert T.evaluate(q,{}) and T.fast(q)({})
                assert witness_term(q,{})['witness'][0]==R.decode(x['path']);counts['synthesis_queries']+=1
            if x.get('status')=='proved_minimum_within_depth':
                original=R.decode(x['original']);form=R.decode(x['form']);p=O.Program.from_data(x['program'])
                assert R.same(p.run(),original==form) and E.cost(form)==x['cost']
                q=R.decode(x['minimum_query']);assert T.evaluate(q,{})==T.fast(q)({})==x['cost'];counts['minimum_queries']+=1
                q=R.decode(x['witness_query']);assert T.evaluate(q,{}) and T.fast(q)({})
                assert witness_term(q,{})['witness'][0]==R.decode(x['path']);counts['representation_witnesses']+=1
            if x.get('status')=='counterexample' and 'query' in x:
                q=R.decode(x['query']);assert T.evaluate(q,{}) and T.fast(q)({})
                assert tuple(x['assignment'].values())==witness_term(q,{})['witness'];counts['counterexamples']+=1
            for item in x.values():visit(item)
        elif isinstance(x,list):
            for item in x:visit(item)
    visit(data);print(json.dumps(counts,indent=2))
if __name__=='__main__':main(sys.argv[1])
