"""Matched full-engine comparisons with a held-out external grader."""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from full_engine import FullEngine
from CP100.run import Workspace, workload, run


def benchmark(order,mode):
    blocks = [block[i:i+12] for block in workload(order) for i in range(0,len(block),12)]
    engine = FullEngine() if mode=='full' else Workspace(learning=mode,horizon=294)
    result = run(engine,blocks)
    if mode=='full':
        result.update(engine.report())
        write('checkpoint' if order=='original' else 'checkpoint_'+order,engine.save())
    return result


def write(name,value):
    path = HERE/(name+'.json')
    wire = json.dumps(value,sort_keys=True,indent=None if name.startswith('checkpoint') else 2)+'\n'
    if path.exists():
        if path.read_text()!=wire:
            raise ValueError('reproduction mismatch '+name)
    else:
        path.write_text(wire)


if __name__=='__main__':
    jobs = {m+'_'+o:(o,m) for o in ('original','shuffle','remix')
            for m in ('full','predictive','off')}
    for name in sys.argv[1:] or jobs:
        start = time.perf_counter()
        data = benchmark(*jobs[name])
        write(name,data)
        print(name,round(time.perf_counter()-start,2),data.get('adopted'),data['kinds']['integer'],flush=True)
