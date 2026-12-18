"""Apply a frozen predictor under a new calibration and deployment schedule."""
import argparse
import json
from pathlib import Path

from worlds import Arena, Bench, HERE, dataset, observe, rows_for, predict, used, decode, raw
from run import digest, SEEDS
from continue_lab import task_from_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', type=Path)
    parser.add_argument('--seed', type=int, choices=SEEDS, required=True)
    parser.add_argument('--schedule', type=int, default=9400)
    args = parser.parse_args()
    result = json.loads((HERE / 'results.json').read_text())
    run = next(r for r in result['runs'] if r['seed'] == args.seed and r['arm'] == 'discover')
    a = Arena()
    cal, _, _ = dataset(a)
    if digest(a, cal.pool) != result['stream']:
        raise ValueError('unexpected equation pool')
    prog, _ = a.unpack(run['state']).args
    selected = [decode(k) for k in used(prog)]
    deploy, cols, counts = observe(cal, args.schedule, selected)
    order, _ = predict(prog, rows_for(cal.pool, deploy, cols), deploy)
    requests = json.loads(args.tasks.read_text())
    if not requests or any(t['kind'] != 'separate' for t in requests):
        raise ValueError('expected a nonempty array of CP88 separate jobs')
    tasks = [task_from_json(a, t) for t in requests]
    print(json.dumps(dict(program=raw(prog), events=counts)))
    for name, ids in [('cold', deploy), ('learned', order)]:
        totals, rows, _ = Bench(a, tasks, cal.pool).run(ids)
        answers = [None if i is None else raw(cal.pool[i]) for i, _, _ in rows]
        print(json.dumps(dict(mode=name, answers=answers, solved=totals['solved'],
                              checks=totals['checks'], reads=totals['reads'])))


if __name__ == '__main__':
    main()
