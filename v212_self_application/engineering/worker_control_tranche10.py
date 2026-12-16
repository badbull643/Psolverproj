"""Matched whole catalogue vs selective activation, both exactly resumed."""
import json
from worker_control_tranche8 import run_control,DATA,POLICY_DATA,CONFIG,CONFIG5

def pair(data,cfg):
    whole=run_control(data,cfg);selective=run_control(data,cfg,selective=True)
    assert [(r['assignment'],r['outcome']) for r in whole['proofs']]==[(r['assignment'],r['outcome']) for r in selective['proofs']]
    assert whole['catalogue_identity']==selective['catalogue_identity']
    assert whole['name_activations']==0 and selective['name_activations']>0 and selective['dormant_starts']>0
    return dict(whole=whole,selective=selective,same_claim_coverage=True,
                same_catalogue=True,same_certificate_wires=whole['proofs']==selective['proofs'],
                paid_saving=whole['result']['paid']-selective['result']['paid'])
if __name__=='__main__':
    print(json.dumps(dict(fixture='exposed engineering only, not holdout',primary_discovery=False,
                          acquisition=pair(DATA,CONFIG),policy=pair(POLICY_DATA,CONFIG5)),indent=2))
