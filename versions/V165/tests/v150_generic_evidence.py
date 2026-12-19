"""Independent actual ordinary term work and dependency consumer.
Evidence store is not a lane-specific operation cache."""
from v150_experiment import *
from psolve.task_capabilities import Capabilities
def main():
    f=frozen();fixed();start=time.process_time_ns()
    expression=T.param('x')*T.param('x')+1;scope=Q.digest(Q.term_data(expression));fn=T.fast(expression)
    results=[]
    for reuse in (True,False):
        s=W.WorkEvidence(32,reuse);s.bind(scope,'term_value',Q.term_data(expression),lambda x:fn({'x':x}))
        requests=tuple(s.evaluate(scope,'term_value',(x,),'evaluation') for x in (3,5,3,7,5,7,3))
        p=Q.Population(Capabilities(f,{}).handlers(),32,2,32)
        x=T.var('_evidence');rel=T.param('_evidence_rows')
        # Ordinary image preserves identity and result, not just equality
        # of output values. Consumer works on actual evidence projection.
        q=T.image(x,rel,T.wrap((x[0],x[4])))
        task=p.submit(Q.descriptor('term',q,env={'_evidence_rows':s.snapshot()}));p.step(task)
        data=p.records[task].public;assert data==frozenset((x.identity,x.value) for x in requests)
        y=T.var('_selected');consumer=p.submit(Q.descriptor('term',T.total(y,T.param('selected'),y[1]),deps=(task,),options={'input_names':('selected',)}));p.step(consumer)
        assert p.records[consumer].public==86 # (3^2+1)+(5^2+1)+(7^2+1)
        results.append(dict(reuse=reuse,requests=[e.identity for e in requests],records=R.encode(s.snapshot()),counts=s.report(),value=p.records[consumer].public,events=p.events))
    assert results[0]['records']==results[1]['records'] and results[0]['events']==results[1]['events']
    out=dict(results=results,cpu_ns=time.process_time_ns()-start)
    print('generic ordinary term evidence reuse',[(r['reuse'],r['counts']['counts'],r['value']) for r in results])
    p=ROOT/'generic_evidence.json'
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(p)));print('exact generic replay')
    else:save(p,out)
if __name__=='__main__':main()
