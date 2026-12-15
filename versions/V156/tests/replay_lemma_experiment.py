"""Replay the transported evidence without relying on the learner."""
import json,sys
from psolve import obligations as O,terms as T,reasoning as R,synthesis as Y,lemmas as L
from psolve.evaluate import witness_term

def main(path):
    data=json.load(open(path))
    lib=L.Library.from_data(data['catalog'])
    counts=dict(lemmas=len(lib.lemmas),proofs=0,queries=0,bound_certificates=0,counterexamples=0)
    def visit(x):
        if isinstance(x,dict):
            if set(('obligation','steps','result'))<=set(x):
                p=O.Program.from_data(x);p.run();counts['proofs']+=1
                return
            if set(('program','environment','limit','arithmetic'))<=set(x):
                assert O.BoundCertificate.from_data(x).verify();counts['bound_certificates']+=1
            if x.get('status') in ('proved_fact','proved_bound') and x.get('program') is not None:
                p=O.Program.from_data(x['program']); actual=p.run()
                q=R.decode(x['query']); goal=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
                if goal.kind=='fact': assert R.same(actual,goal.target)
                else: assert O.BoundCertificate.from_data(x['certificate']).verify(goal.context,{})
                assert T.fast(q)({}) and T.evaluate(q,{})
                assert witness_term(q,{})['witness'][0]==R.decode(x['path'])
                counts['queries']+=1
            if x.get('status')=='counterexample' and 'query' in x:
                q=R.decode(x['query'])
                assert T.evaluate(q,{}) and T.fast(q)({})
                answer=witness_term(q,{})
                assert answer['value'] and tuple(x['assignment'].values())==answer['witness']
                counts['counterexamples']+=1
            for item in x.values(): visit(item)
        elif isinstance(x,list):
            for item in x: visit(item)
    visit(data)
    print(json.dumps(counts,indent=2))
if __name__=='__main__':main(sys.argv[1])
