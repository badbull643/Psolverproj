"""Compare exact acquisition reuse, charged recomputation, exact resume."""
import json
from worker_control_tranche8 import run_control,DATA,POLICY_DATA,CONFIG,CONFIG5
def pair(data,cfg):
    full=run_control(data,cfg,reuse=False);fast=run_control(data,cfg,reuse=True)
    assert full['proofs']==fast['proofs'] and full['catalogue_identity']==fast['catalogue_identity']
    assert full['result']['ticks']==fast['result']['ticks']
    assert full['result']['paid']>fast['result']['paid']
    assert full['result']['preferred']==fast['result']['preferred']=='cold'
    assert full['region_activations']==0 and fast['region_activations']>0
    return dict(full_recompute=full,exact_reuse=fast,same_certificates_and_catalogue=True,
                total_paid_saving=full['result']['paid']-fast['result']['paid'])
if __name__=='__main__':
    print(json.dumps(dict(fixture='exposed engineering only, matched same source and caps',primary_discovery=False,
                          acquisition=pair(DATA,CONFIG),policy=pair(POLICY_DATA,CONFIG5)),indent=2))
