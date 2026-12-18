"""Use CP98's requests, caps, queue, grades and event digests unchanged."""
from collections import defaultdict
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP98.run import Workspace, corpus, run, mixed, ORDERS
from CP99.router import Policy, Router


def campaign(order):
    blocks = list(corpus(order))
    w = Workspace(learning='adaptive',horizon=sum(map(len,blocks)))
    result = run(w,blocks)
    result.update(w.learning.report())
    return result


def transfer():
    pools = defaultdict(list)
    for block in corpus('original'):
        for job,target in block:
            pools[job['kind']].append((job,target))
    # Reuse the precise CP98 donor and recipient split. Only the router adapts.
    kinds = ('fit','separate','integer')
    out = {}
    for source in kinds:
        w = Workspace(learning='shared',horizon=48)
        run(w,[pools[source][:24]])
        wire = w.save()
        for dest in kinds:
            if source==dest:
                continue
            test = Workspace.restore(wire)
            donor = Policy(source,test.learning.banks['*'])
            router = Router(test.a,48,train=False)
            router.latest[source] = donor
            test.learning = router
            result = run(test,[pools[dest][-24:]])
            result.update(router.report())
            out[source+'-'+dest] = result
    return out


def verify_controls():
    for order in ORDERS:
        for mode in ('off','isolated','shared'):
            name = mode+'_'+order
            saved = json.loads((HERE.parent/'CP98'/(name+'.json')).read_text())
            result = mixed(mode,order)
            if saved['events']!=result['events'] or saved['grades']!=result['grades']:
                raise ValueError(name)
            print(name,'matched',flush=True)


if __name__=='__main__':
    jobs = dict(original=lambda:campaign('original'),shuffle=lambda:campaign('shuffle'),
                transfer=transfer,controls=verify_controls)
    for name in sys.argv[1:] or jobs:
        start = time.perf_counter()
        report = jobs[name]()
        if report is not None:
            path = HERE/(name+'.json')
            wire = json.dumps(report,sort_keys=True,indent=2)+'\n'
            if path.exists():
                if path.read_text()!=wire:
                    raise ValueError('reproduction mismatch '+name)
            else:
                path.write_text(wire)
        print(name,round(time.perf_counter()-start,2),flush=True)
