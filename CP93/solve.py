"""Run a stopping program live without generating counterfactual curves."""
import argparse
import json
from pathlib import Path

from policy import Arena, Bench, HERE, dataset, ranker, execute, setup, raw
from continue_lab import task_from_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', type=Path)
    parser.add_argument('--schedule', type=int, default=9900)
    parser.add_argument('--jobs', type=int, help='anticipated reuse including submitted jobs')
    parser.add_argument('--policy', choices=('original', 'varied', 'expanded'), default='expanded')
    args = parser.parse_args()
    requests = json.loads(args.tasks.read_text())
    if not requests or any(t['kind'] != 'separate' for t in requests):
        raise ValueError('supply a nonempty array of CP88 separate jobs')
    jobs = len(requests) if args.jobs is None else args.jobs
    if jobs < len(requests):
        raise ValueError('anticipated batch smaller than submitted batch')
    a = Arena()
    cal, _, _ = dataset(a)
    predictor = ranker(a, cal.pool)
    name = dict(original='results', varied='transfer', expanded='expanded')[args.policy]
    result = json.loads((HERE / (name+'.json')).read_text())
    if name == 'expanded':
        run = result['run']
    else:
        seed = result.get('best', result.get('winner'))
        run = next(r for r in result['runs'] if r['seed'] == seed)
    prog = a.unpack(run['state']).args[0]
    order, state = execute(cal, predictor, args.schedule, prog, jobs)
    tasks = [task_from_json(a, t) for t in requests]
    score, rows, _ = Bench(a, tasks, cal.pool).run(order)
    print(json.dumps(dict(jobs=jobs, calibration=state, setup=setup(state))))
    for i, checks, reads in rows:
        print(json.dumps(dict(equation=None if i is None else raw(cal.pool[i]),
                              checks=checks, reads=reads)))
    print(json.dumps(dict(submitted=len(tasks), solved=score['solved'],
                          charged=setup(state)+score['cost'])))


if __name__ == '__main__':
    main()
