"""Run from a chosen engine checkout, fixtures shared by both versions."""
from pathlib import Path
import json, sys
from psolve.spec import Spec
from psolve.evaluate import answer,shutdown
from psolve import termops as TO, terms as T

def main():
    fixtures=Path(__file__).parent/'fixtures'
    rows=[]
    for fname in ('set_reduction.py','nested_obligation.py','derived_membership.py'):
        spec=Spec(str((fixtures/fname).resolve()))
        cond=spec.cond_term
        s=cond.args[0].args[0]
        red=TO.SetReduction(s,cond.args[1],cond.args[2])
        decisions=[]
        for n in range(1,5):
            e=dict(spec.params,n=n)
            v=red.decide(e) if red.ok else None
            decisions.append(dict(n=n,decision=v))
        direct=answer(spec,spec.params,3)
        shutdown()
        out=dict(control=fname,decisions=decisions,direct=direct)
        if direct.get('symbolic_obligations'):
            from psolve.obligations import BoundCertificate
            proofs=[r['certificate'] for r in direct['symbolic_obligations'] if r['certificate']]
            out['replayed_certificates']=sum(BoundCertificate.from_data(c).verify() for c in proofs)
            assert out['replayed_certificates']==len(proofs)
        rows.append(out)
    print(json.dumps(rows,indent=2,default=str))

if __name__=='__main__': main()
