"""Four matched exposed whole-engine arms; JSON output, not discovery."""
import json
from tranche30_controls import arm,results
from tranche29_controls import report
from psolve.worker import digest

if __name__=='__main__':
    data={}
    for family in ('tagged','observe','return'):
        data[family]={}
        for name,enabled,mode in [('CP30',True,'economic'),('representation_disabled',False,'economic'),
                                  ('both_disabled',False,'disabled'),('construction_disabled',True,'disabled')]:
            e=arm(family,enabled,mode)
            data[family][name]=dict(report(e),representation=e.a.evidence_stats(),
                policy_cost={k:v for k,v in e.m.count.items() if k.startswith('B_representation') or k=='B_export'},
                result_sha256=digest(results(e)))
        arms=data[family]
        assert arms['CP30']['result_sha256']==arms['representation_disabled']['result_sha256']
        assert arms['both_disabled']['result_sha256']==arms['construction_disabled']['result_sha256']
        assert arms['CP30']['paid']<arms['representation_disabled']['paid']
    print(json.dumps(data,indent=2))
