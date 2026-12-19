"""Fork sampled CP100 tournaments and compare complete subsequent blocks."""
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP100.run import Workspace, workload, run, ORDERS
from CP101.branches import Meter, opposite, delta
from CP99.router import fork

ORDERS101 = (*ORDERS,'remix')
STRIDE = 5


def observe(meter,blocks):
    start = meter.read()
    result = run(meter,blocks)
    return delta(start,meter.read()),result


def external_jobs(workspace):
    return [e.args[0].args[2] for e in workspace.journal
            if e.op=='submit' and e.args[0].args[1].atom is None]


def check_inputs(live,other):
    if live.queue or other.queue or external_jobs(live)!=external_jobs(other):
        raise ValueError('mismatched external request histories')


def experiment(order):
    blocks = workload(order)
    w = Workspace(learning='predictive',horizon=sum(map(len,blocks)))
    rows,controls,active,new = [],[],[],[]
    digest = hashlib.sha256()
    def inspect(m,e):
        digest.update(json.dumps(e,sort_keys=True).encode())
        route = e['metrics']['cp98']['route']
        if 'next' not in route or index==len(blocks)-2:
            return
        if (len(w.learning.predictions)-1)%STRIDE:
            return
        other = Meter(opposite(w,e['kind']))
        record = dict(step=len(w.learning.log),block=index//2,kind=e['kind'],
                      incumbent=route['selected'],candidate=route['challenge'],
                      live=route['next'],alternative=other.learning.log[-1]['next'],
                      queued=len(w.queue))
        new.append((record,other,m.read(),other.read(),batch))
    live = Meter(w,inspect)
    for index in range(0,len(blocks),2):
        pair = blocks[index:index+2]
        # In the memory control retain native knowledge but remove every
        # routing layer on both sides for the entire later block.
        if active:
            baseline = run(fork(w),pair)
        initial_totals = live.read()
        for batch,requests in enumerate(pair):
            base_part = run(live,[requests])
            if batch==0:
                base = base_part
            else:
                base['grades'].update(base_part['grades'])
        totals = delta(initial_totals,live.read())
        for record,other in active:
            alt_result = run(fork(other.w),pair)
            controls.append(dict(step=record['step'],kind=record['kind'],block=record['block'],
                                 early=record['early'],base=baseline['grades'],alt=alt_result['grades'],
                                 panel=[baseline['kinds']['panel'].get('correct',0),
                                        alt_result['kinds']['panel'].get('correct',0)],
                                 base_events=baseline['events'],alt_events=alt_result['events'],
                                 base_kinds=baseline['kinds'],alt_kinds=alt_result['kinds']))
            alt,result = observe(other,pair)
            check_inputs(live,other)
            record.update(later=delta(totals,alt),base=base['grades'],alt=result['grades'],
                          panel=[base['kinds']['panel'].get('correct',0),
                                 result['kinds']['panel'].get('correct',0)],
                          shadow_events=result['events'],shadow_kinds=result['kinds'])
            rows.append(record)
        active = []
        for record,other,before,initial,started in new:
            while other.queue:
                other.step()
            # Panel and bulk submissions enter the workspace separately.
            # A fork during the panel still needs the subsequent bulk requests.
            for remaining in pair[started+1:]:
                run(other,[remaining])
            check_inputs(live,other)
            record['early'] = delta(delta(before,live.read()),delta(initial,other.read()))
            active.append((record,other))
        new.clear()
        print(order,index//2,len(rows),len(active),flush=True)
    reference = json.loads((HERE.parent/'CP100'/('live_'+order+'.json')).read_text())
    if digest.hexdigest()!=reference['events']:
        raise ValueError('fork changed live path')
    return [dict(order=order,events=digest.hexdigest(),records=data) for data in (rows,controls)]


def write(name,data):
    path = HERE/(name+'.json')
    wire = json.dumps(data,sort_keys=True,indent=2)+'\n'
    if path.exists():
        if path.read_text()!=wire:
            raise ValueError('reproduction mismatch '+name)
    else:
        path.write_text(wire)


if __name__=='__main__':
    for order in sys.argv[1:] or ORDERS101:
        if order not in ORDERS101:
            raise ValueError(order)
        start = time.perf_counter()
        live,memory = experiment(order)
        write(order,live)
        write('memory_'+order,memory)
        print(order,round(time.perf_counter()-start,2),flush=True)
