"""Matched whole-engine structural controls (not discovery)."""
import json
from tranche31_controls import arm,raw_outputs
from tranche29_controls import report
from psolve.worker import digest

def main():
    data={}
    for family in ('tagged','observe','return'):
        data[family]={}
        for name,composition,mode in [('CP31',True,'economic'),('CP30_ablation',False,'economic'),
                                      ('CP31_construction_disabled',True,'disabled'),('CP30_construction_disabled',False,'disabled')]:
            e=arm(family,composition,mode)
            costs={k:v for k,v in e.m.count.items() if k.startswith('strategy_') or k.startswith('B_representation') or k=='B_export'}
            reports=[dict(inline=r.args[1].atom,composed=r.args[2].atom,preparation_paid=r.args[3].atom,
                          observed=r.args[4].atom,admitted=r.args[5].atom,planner_arms_paid=r.args[6].atom,
                          measured_combined_acquisition=r.args[7].atom) for r in e.tasks.memo.reports.values()]
            data[family][name]=dict(report(e),composition=reports,paid_components=costs,raw_output_sha256=digest(raw_outputs(e)))
        arms=data[family]
        assert arms['CP31']['raw_output_sha256']==arms['CP30_ablation']['raw_output_sha256']
        assert arms['CP31_construction_disabled']['raw_output_sha256']==arms['CP30_construction_disabled']['raw_output_sha256']
        assert arms['CP31']['paid']<arms['CP30_ablation']['paid']
    print(json.dumps(data,indent=2))
if __name__=='__main__':main()
