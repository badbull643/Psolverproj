"""Correction to V87 (logged): the frozen 'local' baseline called repair() on an empty start, which returns at once (value 0).
Corrected baseline: one random greedy fill, then the same repair() for the rest of T = 25 s. Engine and CP-SAT rows are untouched."""
import sys, os, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run_v87 as R
out = sys.argv[1]
for group, make in R.PROBLEMS:
    P = make(); rng = random.Random(0); clock = R.V8.Clock(R.T); t_end = time.perf_counter() + R.T
    P.reset(); order = list(range(P.N)); rng.shuffle(order)
    for i in order:
        if P.can_add(i): P.add(i)
    start = list(P.chosen); P.reset()
    S = R.E9.repair(P, start, t_end, [], clock, rng)
    row = dict(problem=P.name, local_fixed=len(S), greedy_start=len(start), valid=P.valid(S))
    json.dump(sorted(S), open(os.path.join(out, f"localfix_{make.__name__}.json"), "w"))
    open(os.path.join(out, "v87_local_fix.jsonl"), "a").write(json.dumps(row) + "\n"); print(row, flush=True)
