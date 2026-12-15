"""Development experiment applying the solver's necessity tests to its rules."""
import json
from psolve import obligations as O, terms as T
from psolve.spec import Spec
from pathlib import Path

def main():
    fixture=Path(__file__).parent/'fixtures'/'derived_membership.py'
    spec=Spec(str(fixture))
    cond=spec.cond_term; name=cond.args[0].args[0]
    o=O.UpperBoundObligation.create(name,cond.args[1],cond.args[2])
    env=dict(spec.params,n=4)
    report=O.necessity_audit(o,env)
    status,model=O.countermodel(o,env,3,16)
    report['countermodel']={'status':status,'model':model.to_data() if model else None}
    assert model and model.verify(o,env)
    report['bounded_probe_at_16']=O.countermodel(o,env,16,16)[0]
    c=O.BoundCertificate.from_data(report['baseline']['certificate'])
    assert c.verify(o,env)
    report['derived_statement']=T.show(c.program.run())
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
