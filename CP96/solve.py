"""Use CP96 groups to order CP88 separate jobs. A null equation is a bounded miss."""
import argparse
from pathlib import Path
from abstract import Arena, Bench, Random, dataset, json, raw
from transfer import restore, use
from continue_lab import task_from_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', type=Path)
    parser.add_argument('--seed', type=int, default=963000)
    args = parser.parse_args()
    requests = json.loads(args.tasks.read_text())
    if not requests or any(t['kind'] != 'separate' for t in requests):
        raise ValueError('expected a nonempty array of CP88 separate jobs')
    a = Arena()
    pool = dataset(a)[0].pool
    tasks = [task_from_json(a, row) for row in requests]
    labels, priority, quota = restore(a, pool)
    incoming = Random(args.seed).sample(range(len(pool)), len(pool))
    order, overhead = use(pool, labels, priority, quota, incoming)
    score, rows, _ = Bench(a, tasks, pool).run(order, overhead)
    for i, checks, reads in rows:
        print(json.dumps(dict(equation=raw(pool[i]) if i is not None else None,
                              group=labels[i] if i is not None else None,
                              checks=checks, reads=reads)))
    print(json.dumps(score))


if __name__ == '__main__':
    main()
