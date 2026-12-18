from core import closure, audit
import json
base=(0,1)
neg=(0,0)
conj=(base,base)
disj=(neg,(1,1))
for name,gates in [('scaffold',[base,neg,conj,disj]),('partial',[base,neg]),('bare',[base]),('negative',[neg])]:
    # Erase all acquired and supplied composite terms at each boundary.
    bank,cost=closure(gates,500)
    assert all(audit(t,2)==v for v,t in bank.items())
    print(json.dumps(dict(arm=name,work=cost,terms=bank)))
