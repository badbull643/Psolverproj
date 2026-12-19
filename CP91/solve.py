"""Apply a saved CP91 policy using only its selected recording points."""
import argparse
import json
from pathlib import Path

from probes import Arena, Bench, HERE, inputs, raw
from run import digest, replay
from continue_lab import task_from_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', type=Path)
    parser.add_argument('--seed', type=int, choices=[90, 91, 92], required=True)
    args = parser.parse_args()
    saved = json.loads((HERE / 'results.json').read_text())
    row = next(r for r in saved['runs'] if r['arm'] == 'discover' and r['seed'] == args.seed)
    a = Arena()
    archive, pool = inputs(a)
    if digest(a, a.seq(*pool)) != saved['stream']:
        raise ValueError('unexpected CP88 candidate stream')
    train = [t for t in archive if len(t.args[0].args) <= 5]
    program, _ = a.unpack(row['state']).args
    plan, columns, events = replay(a, pool, train, program)
    if events != row['events']:
        raise ValueError('unexpected observation stream')
    print(json.dumps(dict(selected=list(columns), events=events)))
    requests = json.loads(args.tasks.read_text())
    if not requests or any(r['kind'] != 'separate' for r in requests):
        raise ValueError('expected a nonempty array of CP88 separate requests')
    tasks = [task_from_json(a, r) for r in requests]
    score, rows, _ = Bench(a, tasks, pool).run(*plan)
    for i, checks, reads in rows:
        print(json.dumps(dict(equation=raw(pool[i]) if i is not None else None,
                              checks=checks, reads=reads)))
    print(json.dumps(score))


if __name__ == '__main__':
    main()
