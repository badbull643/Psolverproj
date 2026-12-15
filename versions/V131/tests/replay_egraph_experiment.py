"""Replay partitions, selected equality certificates and portable queries."""
import json,sys
from psolve import egraph as G,equivalence as E,obligations as O,terms as T,reasoning as R,synthesis as Y
from psolve.evaluate import witness_term

def main(path):
    data=json.load(open(path));lib=E.Library.from_data(data['catalog'])
    counts=dict(schemes=len(lib.schemes),proofs=0,graphs=0,graph_unions=0,graph_proof_steps=0,frontier_minimum_queries=0,frontier_witness_queries=0,v121_minimum_queries=0,synthesis_queries=0,bound_certificates=0,counterexamples=0)
    def visit(x):
        if isinstance(x,dict):
            if set(('context','steps','nodes','classes','unions'))<=set(x):
                s=G.verify_snapshot(x);counts['graphs']+=1;counts['graph_unions']+=s['unions'];counts['graph_proof_steps']+=s['proof_steps'];return
            if set(('obligation','steps','result'))<=set(x):
                O.Program.from_data(x).run();counts['proofs']+=1;return
            if set(('program','environment','limit','arithmetic'))<=set(x):
                assert O.BoundCertificate.from_data(x).verify();counts['bound_certificates']+=1
            if x.get('status') in ('proved_fact','proved_bound') and x.get('program') is not None:
                p=O.Program.from_data(x['program']);actual=p.run();q=R.decode(x['query']);goal=Y.Goal.from_data(json.loads(q.args[2].args[0].args[0]))
                if goal.kind=='fact':assert R.same(actual,goal.target)
                else:assert O.BoundCertificate.from_data(x['certificate']).verify(goal.context,{})
                assert T.fast(q)({}) and T.evaluate(q,{}) and witness_term(q,{})['witness'][0]==R.decode(x['path'])
                counts['synthesis_queries']+=1
            if x.get('status')=='proved_representation':
                p=O.Program.from_data(x['program']);original=R.decode(x['original']);form=R.decode(x['form'])
                assert R.same(p.run(),original==form)
                assert E.cost(form)==x['costs']['size']
                q=R.decode(x['minimum_query']);assert T.evaluate(q,{})==T.fast(q)({})==x['score'];counts['frontier_minimum_queries']+=1
                q=R.decode(x['witness_query']);assert T.evaluate(q,{}) and T.fast(q)({})
                row=witness_term(q,{})['witness'];assert R.same(R.decode(json.loads(row[4])),form)
                counts['frontier_witness_queries']+=1
            if x.get('status')=='proved_minimum_within_depth':
                q=R.decode(x['minimum_query']);assert T.fast(q)({})==T.evaluate(q,{})==x['cost']
                assert R.same(O.Program.from_data(x['program']).run(),R.decode(x['original'])==R.decode(x['form']))
                counts['v121_minimum_queries']+=1
            if x.get('status')=='counterexample' and 'query' in x:
                q=R.decode(x['query']);assert T.fast(q)({}) and T.evaluate(q,{})
                assert tuple(x['assignment'].values())==witness_term(q,{})['witness'];counts['counterexamples']+=1
            for item in x.values():visit(item)
        elif isinstance(x,list):
            for item in x:visit(item)
    visit(data);print(json.dumps(counts,indent=2))
if __name__=='__main__':main(sys.argv[1])
