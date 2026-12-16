"""Matched exposed no-experiment vs actual portfolio self-application."""
import json
from worker_control_tranche8 import run_control,DATA,POLICY_DATA,CONFIG,CONFIG5

def pair(data,cfg):
    old=run_control(data,cfg,selective=True)
    new=run_control(data,cfg,selective=True,portfolio_experiments=True)
    assert old['catalogue_identity']==new['catalogue_identity']
    assert [(r['assignment'],r['outcome']) for r in old['proofs']]==[(r['assignment'],r['outcome']) for r in new['proofs']]
    assert not old['portfolio_arms'] and new['portfolio_arms']
    assert new['portfolio_rollbacks']==len(new['portfolio_decisions'])
    return dict(no_experiments=old,experiments=new,same_claim_coverage=True,same_catalogue=True,
                same_certificate_wires=old['proofs']==new['proofs'],paid_delta=new['result']['paid']-old['result']['paid'])
if __name__=='__main__':
    print(json.dumps(dict(fixture='exposed engineering only, not holdout',primary_discovery=False,
                          acquisition=pair(DATA,CONFIG),policy=pair(POLICY_DATA,CONFIG5)),indent=2))
