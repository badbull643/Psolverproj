"""Replay the saved B search method on an arbitrary positive workload profile."""
import argparse
import json
from engine import Arena, HERE, Problem, baseline, raw, search, source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, nargs='+', default=[11, 45, 125, 330, 880])
    parser.add_argument('--seed', type=int, default=94500)
    parser.add_argument('--trace', action='store_true', help='emit proposed programs and scores')
    args = parser.parse_args()
    if min(args.jobs) < 1:
        parser.error('job counts must be positive')
    a = Arena()
    method = a.unpack(json.loads((HERE/'results.json').read_text())['method'])
    paths, _ = source()
    task = Problem(a, paths, args.jobs)
    for arm, proc in [('fixed', baseline(a)), ('learned', method), ('no_history', method)]:
        trace = [] if args.trace else None
        r = search(task, proc, args.seed, blank=arm == 'no_history', trace=trace)
        r['winner'] = raw(r['winner'])
        print(json.dumps(dict(arm=arm, method=raw(proc), result=r, trace=trace)))


if __name__ == '__main__':
    main()
