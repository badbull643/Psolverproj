"""Apply saved consequence programs to a new PSolver request stream."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP101.discover import predict, sign
from CP101.run import Workspace, Meter, opposite, delta


def drain(meter):
    before = meter.read()
    while meter.queue:
        meter.step()
    return delta(before,meter.read())


def intervene(workspace,requests,choice):
    if workspace.queue or choice<1:
        raise ValueError('need an idle workspace and positive choice index')
    live = Meter(workspace)
    for row in requests:
        live.enqueue(row)
    seen = 0
    while live.queue:
        event = live.step()
        route = event['metrics']['cp98']['route']
        if 'next' in route:
            seen += 1
            if seen==choice:
                other = Meter(opposite(workspace,event['kind']))
                early = delta(drain(live),drain(other))
                return live,other,early,route
    raise ValueError(f'only {seen} completed choices, supply more search requests')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('initial',type=Path,help='JSON array of workspace requests')
    parser.add_argument('--choice',type=int,default=1)
    parser.add_argument('--later',type=Path,help='optional subsequent requests for testing')
    parser.add_argument('--horizon',type=int,default=294)
    args = parser.parse_args()
    w = Workspace(learning='predictive',horizon=args.horizon)
    live,alt,early,route = intervene(w,json.loads(args.initial.read_text()),args.choice)
    models = json.loads((HERE/'model.json').read_text())['models']
    calls = {k:v[0] for k,v in predict(w.a,models,[early]).items()}
    print(json.dumps(dict(decision=route,early=early,forecast=calls)),flush=True)
    if args.later:
        for job in json.loads(args.later.read_text()):
            live.enqueue(job)
            alt.enqueue(job)
        effect = delta(drain(live),drain(alt))
        print(json.dumps(dict(effect=effect,observed={k:sign(effect.get(k,0)) for k in calls})))


if __name__=='__main__':
    main()
