"""Live recursive strategy-task capability controls, not primary discovery."""
import json
from tranche29_controls import population,return_population,complete,events
from tranche32_controls import mixed,with_episode
from tranche33_controls import enable,original_outputs
from tranche31_controls import raw_outputs
from psolve import strategy_tasks as ST
from psolve.worker import digest
from psolve.base_objects import Arena

def examine(make,width):
    baseline=complete(make());legacy=complete(with_episode(make(),width));e=complete(enable(make(),width))
    a=e.a;memo=e.tasks.memo;t=e.strategy_episode.request;report=e.strategy_episode.report
    p=memo[t].args[2];source=memo[p.args[2]];compose=memo[p.args[7]]
    count=original_outputs(e,baseline);old=a.m;a.m=None
    try:
        transfer=memo[p.args[6]].args[1].args[0]
        obs=memo[p.args[8]].args[1].args[0]
        rows=[dict(kind=q.op,extent=list(ST.parts(a,q)[1:]),sha256=digest(Arena.pack(a,q))) for q in memo if q.op in ST.KINDS]
        shared=any(z['status']=='shared_task_result' and z['task']==Arena.pack(a,source.args[1].args[1].args[0]) for z in e.events)
        definitions=[digest(Arena.pack(a,r.args[1].args[0])) for r in (source,compose)]
        chosen=report.args[2].atom;observed_width=obs.args[2].atom
    finally:a.m=old
    return dict(ordinary_requests_checked_equal=count,ordinary_output_sha256=digest(raw_outputs(baseline)),CP31_path_paid=baseline.m.paid,
                CP32_atomic_paid=legacy.m.paid,CP33_recursive_paid=e.m.paid,CP33_expansions=e.expansions,
                checked_strategy_nodes=rows,selected_mask=chosen,acquired_definition_hashes=definitions,
                actual_transfer_roles=[v.op for v in transfer.args],actual_composed_observation_width=observed_width,
                exact_shared_builder_dependency=shared,math_library_empty=not e.learn.entries,grammar_definitions_empty=not e.growth.defs,
                terminal=events(e,'strategy_episode_terminal')[0],arms=events(e,'strategy_episode_selected')[0]['arms'])

def main():
    print(json.dumps(dict(tagged=examine(lambda:population(12),1),mixed=examine(lambda:mixed(0),2),
                          return_family=examine(return_population,1)),indent=2))
if __name__=='__main__':main()
