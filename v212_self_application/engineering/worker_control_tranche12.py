"""All three matched exposed modes, exact resumed ledgers."""
import json
from worker_control_tranche8 import run_control,DATA,POLICY_DATA,CONFIG,CONFIG5

def compare(data,cfg):
    old=run_control(data,cfg,selective=True)
    eager=run_control(data,cfg,selective=True,portfolio_experiments=True)
    gated=run_control(data,cfg,selective=True,portfolio_experiments=True,economic_experiments=True)
    for arm in (eager,gated):
        assert old['catalogue_identity']==arm['catalogue_identity']
        assert [(r['assignment'],r['outcome']) for r in old['proofs']]==[(r['assignment'],r['outcome']) for r in arm['proofs']]
    assert eager['portfolio_arms'] and not old['portfolio_arms']
    assert gated['economy_events']
    return dict(selective=old,eager=eager,gated=gated,same_certificate_wires=old['proofs']==eager['proofs']==gated['proofs'],
                gated_delta_vs_selective=gated['result']['paid']-old['result']['paid'],
                gated_delta_vs_eager=gated['result']['paid']-eager['result']['paid'])
if __name__=='__main__':
    print(json.dumps(dict(fixture='exposed engineering only, not holdout',primary_discovery=False,
                          acquisition=compare(DATA,CONFIG),policy=compare(POLICY_DATA,CONFIG5)),indent=2))
