"""Run the exposed control directly and replay returned conditional facts."""
import json
from psolve.spec import Spec
from psolve.evaluate import answer, shutdown
from psolve.reasoning import Derivation
if __name__ == '__main__':
    spec=Spec('tests/fixtures/set_reduction.py')
    r=answer(spec,spec.params,8)
    shutdown()
    with open('runs/v119_development/direct_demo.json','w') as f: json.dump(r,f,indent=2,default=str)
    print('status:',r['status'],'answer:',r.get('value'))
    proofs=r.get('symbolic_derivations',[])
    assert r['status']=='done' and r['value']==4 and proofs
    assert all(Derivation.from_data(p).verify() for p in proofs)
    print(f'{len(proofs)} conditional symbolic derivations replayed')
    from psolve.obligations import BoundCertificate
    certs=[row['certificate'] for row in r.get('symbolic_obligations',[]) if row['certificate']]
    assert certs and all(BoundCertificate.from_data(c).verify() for c in certs)
    print(f'{len(certs)} arithmetic + symbolic bound certificates replayed')
