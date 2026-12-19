"""Replay all CP101 branches with changed external grades and isolate causes."""
from pathlib import Path
import hashlib
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP101.run import Workspace, workload, run, Meter, opposite, check_inputs, ORDERS101
from CP101.discover import load
from CP102.intervene import trial


def cases(order):
    return [r for r in load(order) if r['base']!=r['alt'] or r['panel'][0]!=r['panel'][1]]


def write(name,data):
    path = HERE/(name+'.json')
    wire = json.dumps(data,sort_keys=True,indent=2)+'\n'
    if path.exists() and path.read_text()!=wire:
        raise ValueError('reproduction mismatch '+name)
    if not path.exists():
        path.write_text(wire)


def experiment(order,only=None,study=None):
    blocks = workload(order)
    w = Workspace(learning='predictive',horizon=sum(map(len,blocks)))
    wanted = {r['step']:r for r in cases(order) if only is None or r['step']==only}
    if not wanted:
        raise ValueError('no matching grade changes')
    pending = []
    digest = hashlib.sha256()
    def inspect(m,e):
        digest.update(json.dumps(e,sort_keys=True).encode())
        step = len(w.learning.log)
        if step in wanted:
            r = wanted[step]
            if r['block']!=index//2 or r['live']!=e['metrics']['cp98']['route']['next']:
                raise ValueError('choice mismatch')
            pending.append((r,opposite(w,e['kind']),batch))
    meter = Meter(w,inspect)
    done = []
    for index in range(0,len(blocks),2):
        pair = blocks[index:index+2]
        for batch,requests in enumerate(pair):
            run(meter,[requests])
        for record,other,started in pending:
            while other.queue:
                other.step()
            run(other,pair[started+1:])
            check_inputs(w,other)
            name = order+'_'+str(record['step'])
            def progress(*args):
                print(name,*args,flush=True)
            progress('start')
            if study is not None:
                if only is None:
                    raise ValueError('choose one boundary for refinement')
                return study(name,w,other,blocks[index+2:index+4])
            outcome = trial(w,other,blocks[index+2:index+4],record,progress)
            write(name,outcome)
            done.append(record['step'])
        pending.clear()
    if sorted(done)!=sorted(wanted) or digest.hexdigest()!=json.loads(
            (HERE.parent/'CP101'/(order+'.json')).read_text())['events']:
        raise ValueError('missing case or altered live path')


if __name__=='__main__':
    for spec in sys.argv[1:] or ORDERS101:
        order,_,step = spec.partition('_')
        if order not in ORDERS101:
            raise ValueError(order)
        start = time.perf_counter()
        experiment(order,int(step) if step else None)
        print(spec,round(time.perf_counter()-start,2),flush=True)
