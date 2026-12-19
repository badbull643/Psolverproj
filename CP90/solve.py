"""Apply a saved CP90 policy to a JSON array of CP88 separate requests."""
import argparse
import json
from pathlib import Path

from search import Arena, Bench, HERE, inputs, raw
from continue_lab import task_from_json
from evolve import FIELDS, rank
from run import digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', type=Path)
    parser.add_argument('--arm', choices=['adaptive', 'fixed', 'matched'], required=True)
    parser.add_argument('--seed', type=int, choices=[90, 91, 92], required=True)
    args = parser.parse_args()
    result = json.loads((HERE / 'results.json').read_text())
    run = next(r for r in result['runs'] if (r['arm'], r['seed']) == (args.arm, args.seed))
    a = Arena()
    _, pool = inputs(a)
    if digest(a, a.seq(*pool)) != result['stream']:
        raise ValueError('candidate stream changed')
    program, _ = a.unpack(run['state']).args
    data = a.unpack(result['features'])
    features = [dict(zip(FIELDS, a.value(row), strict=True)) for row in data.args]
    requests = json.loads(args.tasks.read_text())
    if not requests or any(row['kind'] != 'separate' for row in requests):
        raise ValueError('expected one or more separate requests')
    tasks = [task_from_json(a, row) for row in requests]
    totals, rows, _ = Bench(a, tasks, pool).run(*rank(program, features))
    for i, checks, reads in rows:
        print(json.dumps(dict(equation=raw(pool[i]) if i is not None else None,
                              checks=checks, reads=reads)))
    print(json.dumps(totals))


if __name__ == '__main__':
    main()
