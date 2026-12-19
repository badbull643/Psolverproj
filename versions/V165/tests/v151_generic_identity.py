"""Actual ordinary term descriptors and dependent consumer, not lane syntax."""
from v151_experiment import *
from psolve import structural_identity as I, reference_evidence as E
from psolve.task_capabilities import Capabilities

def main():
    f=frozen151();expr=T.param('x')*T.param('x')+1;scope=Q.digest(Q.term_data(expr));fn=T.fast(expr)
    controls=[]
    for mode in ('wire','reintern','carry'):
        s=W.WorkEvidence(32) if mode=='wire' else E.ReferenceEvidence(32)
        a=I.Arena(4096) if mode=='wire' else s.arena
        s.bind(scope,'term_value',Q.term_data(expr),lambda x:fn({'x':x}))
        ds=tuple(Q.descriptor('term',expr,env={'x':x}) for x in (3,5,3,7,5,7,3))
        # The same ordinary goal is structurally shared across distinct
        # descriptors; each descriptor remains independently validated.
        refs=tuple(a.intern(d) for d in ds)
        assert refs[0] is refs[2] and a.resolve(refs[0])[Q.GOAL] is a.resolve(refs[1])[Q.GOAL]
        xs=[3,5,3,7,5,7,3];inputs={x:a.intern(x) for x in set(xs)}
        requests=tuple(s.references(scope,'term_value',(inputs[x],),'evaluation') if mode=='carry' else s.evaluate(scope,'term_value',(x,),'evaluation') for x in xs)
        p=Q.Population(Capabilities(f,{}).handlers(),32,2,32)
        ids=p.submit_many(tuple(a.resolve(h) for h in refs))
        assert ids==tuple(Q.digest(d) for d in ds)
        for i in dict.fromkeys(ids):p.step(i)
        x=T.var('_evidence');rel=T.param('_evidence_rows');q=T.image(x,rel,T.wrap((x[0],x[4])))
        task=p.submit(a.resolve(a.intern(Q.descriptor('term',q,env={'_evidence_rows':s.snapshot()}))));p.step(task)
        assert p.records[task].public==frozenset((x.identity,x.value) for x in requests)
        y=T.var('_selected');d=Q.descriptor('term',T.total(y,T.param('selected'),y[1]),deps=(task,),options={'input_names':('selected',)})
        consumer=p.submit(a.resolve(a.intern(d)));p.step(consumer)
        assert p.records[consumer].public==86
        controls.append(dict(mode=mode,requests=[x.identity for x in requests],records=R.encode(s.snapshot()),counts=s.report(),value=p.records[consumer].public,events=p.events,task_ids=ids,arena=a.report()))
    for r in controls[1:]:
        for k in ('requests','records','value','events','task_ids'):assert controls[0][k]==r[k],k
    out=dict(results=controls)
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(ROOT/'generic_identity.json')))
    else:save(ROOT/'generic_identity.json',out)
    print('generic descriptor and evidence parity, consumer',controls[0]['value'],flush=True)
if __name__=='__main__':main()
