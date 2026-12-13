"""V86 frozen comparison: hand-built V83 engine vs the generic engine with automatic setup.
Same instances as V83 plus x+y=3z (N=150), T = 20 s each, seed 0, run one after the other on one machine.
Usage: python -B run_v86.py OUT"""
import sys, os, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "v83", "code"))
import generic as G, v83_engine as E83, v79_problems as PR, v78_engine as V8, v79_engine as E9, moves_v79 as mv

T = 20.0
CASES = [("no3", 12), ("corner", 9), ("rect", 10), ("sidon2d", 9), ("rect", 13), ("corner", 12), ("x3z", 150)]
HAND = {"no3": PR.DEV["no3"], "corner": PR.EVAL["corner"], "sidon2d": PR.EVAL["sidon2d"],
        "rect": PR.RETEST["rect"], "x3z": PR.RETEST["x3z"]}

def encoding_check(H, P, rng, trials=300):
    """The generic format must accept exactly the sets the hand-built checker accepts."""
    bad = 0
    for t in range(trials):
        if t % 2:                                   # random maximal-ish valid set grown by the hand checker
            H.reset(); order = list(range(H.N)); rng.shuffle(order)
            for i in order:
                if H.can_add(i): H.add(i)
            S = list(H.chosen); H.reset()
            if rng.random() < 0.5 and S: S = S + [rng.choice([i for i in range(H.N) if i not in S] or S)]
        else:
            S = rng.sample(range(H.N), rng.randint(1, min(H.N, 12)))
        S = list(dict.fromkeys(S))
        bad += H.valid(S) != P.valid(S)
    return bad

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); rng = random.Random(1)
    for kind, n in CASES:
        H = HAND[kind](n); P = G.FRONT[kind](n)
        mism = encoding_check(H, P, rng)
        hb, _, htr, hst = E83.engine(H, T, lattice=True)
        gb, _, gtr, gst, info = G.engine(P, T)
        f = mv.features(H.name, *H.spec); maps = E9.pmaps(H, f["problem_symmetries"])
        hand_group = len(V8.close_group(maps, H.N)) if maps else 1
        row = dict(problem=kind, n=n, encoding_mismatches=mism, hand_group_order=hand_group,
                   hand_value=len(hb), hand_valid=H.valid(hb), generic_value=len(gb),
                   generic_valid=P.valid(gb) and H.valid(gb), hand_trace=htr, generic_trace=gtr,
                   generic_stats=gst, **info)
        open(os.path.join(out, "v86.jsonl"), "a").write(json.dumps(row, default=str) + "\n")
        json.dump(sorted(gb), open(os.path.join(out, f"generic_{kind}_{n}.json"), "w"))
        print({k: row[k] for k in ("problem", "n", "encoding_mismatches", "hand_value", "generic_value",
                                   "generic_valid", "hand_group_order", "group_order", "generators", "setup_seconds")},
              {"langs": gst["languages"], "cert": gst["certified"]}, flush=True)
