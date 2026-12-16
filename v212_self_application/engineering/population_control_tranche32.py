"""Actual opt-in full-path experiments; no mathematical discovery."""
import json
from tranche29_controls import population,return_population,complete,events
from tranche31_controls import raw_outputs
from tranche32_controls import with_episode,mixed
from psolve.worker import digest
from psolve.strategy_episode import comparable

def arm(e):
    complete(e)
    out=dict(paid=e.m.paid,expansions=e.expansions,status=e.status,raw_output_sha256=digest(raw_outputs(e)))
    ev=events(e,'strategy_episode_selected')
    if ev:
        r=e.strategy_episode.report;old=e.a.m;e.a.m=None
        try:comparison=[dict(mask=i,matching=comparable(e.a,row,r.args[1].args[0])) for i,row in enumerate(r.args[1].args)]
        finally:e.a.m=old
        out.update(experiment=ev[0],terminal=events(e,'strategy_episode_terminal')[0],comparison=comparison)
    return out

def main():
    cases={'tagged':lambda:population(12),'observe':lambda:population(12,family='observe'),'return':return_population,
           'mixed':lambda:mixed(0)}
    data={}
    for name,make in cases.items():
        base=arm(make());trial=arm(with_episode(make(),2 if name=='mixed' else 1))
        assert base['raw_output_sha256']==trial['raw_output_sha256']
        data[name]=dict(CP31_compatible=base,CP32_opt_in=trial)
    print(json.dumps(data,indent=2))
if __name__=='__main__':main()
