"""Solve one encoded problem: python -m psolve.run ENCODING.py [--budget 600] [--library lib.json] [--out result.json]

Stages, each with a share of the time budget:
  1 direct      evaluate the answer at the stated size, if that finishes
  2 small cases vary each constant of the statement and evaluate the answer at small values
  3 describe    fit the small-case results with the description library; if nothing fits, certify why and build
  4 full size   for optimisation and counting: learn the condition's structure, then solve exactly, or search locally
  5 answer      choose by strength of evidence; write a plain-text evidence report and a JSON record
Nothing in this file refers to a particular problem.
"""
import argparse, json, os, random, sys, time
from fractions import Fraction as Fr
from .spec import Spec
from .evaluate import answer, shutdown
from .describe import describe_numeric, describe_bool, run_of
from .build import build_numeric, build_bool
from .structure import learn_forbidden, explain_check, cpsat, local_search, size_is_score, monotonicity, cegar
from .spaces import Subsets

STRENGTH = {'exhaustive': 5, 'exact-structure': 4, 'pattern': 3, 'search': 2, 'partial': 1}

def norm(v):
    if isinstance(v, Fr): return int(v) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    if isinstance(v, frozenset): return sorted(v)
    if isinstance(v, (list, tuple)): return [norm(x) for x in v]
    return v

def short(x, n=200):
    s = repr(norm(x)) if not isinstance(x, str) else x
    return s if len(s) <= n else s[:n] + ' ...'

def load_library(path):
    if path and os.path.exists(path): return json.load(open(path))
    return []

def sweep(spec, P, p, mode, deadline, per_eval=3.0, rng=None):
    """Evaluate the answer with constant p varied over small values. Invalid combinations are skipped."""
    seq = {}; skipped = []; timeouts = 0
    actual = P[p]; top = actual if isinstance(actual, int) else 30
    for v in range(0, max(top, 1) + 1):
        if time.time() > deadline: break
        if v == actual and mode == 'others_actual': break      # that is the direct evaluation
        Q = dict(P)
        if mode == 'others_small':
            for k in spec.numeric_params():
                if k != p: Q[k] = min(P[k], 3) if P[k] > 3 else P[k]
        Q[p] = v
        r = answer(spec, Q, min(per_eval, max(0.2, deadline - time.time())))
        if r['status'] == 'done': seq[v] = r['value']; timeouts = 0
        elif r['status'] == 'error': skipped.append(v)
        else:
            timeouts += 1
            if seq and timeouts >= 2: break
            if not seq and timeouts >= 3: break
    return seq, skipped

def solve(path, budget=600.0, library_path=None, seed=0):
    t0 = time.time(); rng = random.Random(seed)
    spec = Spec(path); rec = dict(problem=spec.name, kind=spec.kind, params=spec.params, budget=budget, stages={})
    lines = [f'EVIDENCE REPORT for {spec.name}', f'Question kind: {spec.kind}; constants: {spec.params}']
    if spec.outside:
        rec.update(answer=None, strength=None, outside=spec.outside)
        lines.append(f'The problem is outside the solver format: {spec.outside}')
        return rec, '\n'.join(lines)
    errs = spec.problems()
    if errs:
        rec.update(answer=None, strength=None, format_errors=errs)
        lines.append('The encoding does not fit the format: ' + '; '.join(errs)); return rec, '\n'.join(lines)
    P = spec.params; library = load_library(library_path)
    cands = []    # (strength, value, how)
    end = lambda share: t0 + budget * share

    # 1 · direct
    r = answer(spec, P, budget * 0.2)
    rec['stages']['direct'] = {k: short(v) for k, v in r.items() if k not in ('trace',)}
    if r['status'] == 'done':
        cands.append(('exhaustive', r['value'], 'evaluated exhaustively at the stated size'))
        lines.append(f'Direct evaluation at the stated size finished in {r["seconds"]} s: {short(r["value"])}' +
                     (f' (example: {short(r.get("witness"))})' if r.get('witness') is not None else ''))
    elif r['status'] == 'error':
        lines.append(f'Direct evaluation failed with an error: {r.get("error")}')
    else:
        msg = f'Direct evaluation did not finish in {r["seconds"]} s'
        if spec.kind in ('all', 'sum') and r.get('found') is not None:
            msg += f'; searched up to {short(r.get("last"))}, found {short(r.get("found"))}'
            cands.append(('partial', r['value'], f'all solutions up to {short(r.get("last"))} (the search did not finish)'))
        if spec.kind == 'count' and r.get('partial_count') is not None:
            cands.append(('partial', r['partial_count'], f'count over an infinite space, as far as the search got ({short(r.get("last"), 60)}); last solution at {short(r.get("last_hit"), 60)}'))
            msg += f'; counted {r["partial_count"]} so far, searched to {short(r.get("last"), 60)}, last solution at {short(r.get("last_hit"), 60)}'
        if spec.kind in ('max', 'min') and r.get('value') is not None:
            cands.append(('partial', r['value'], 'best found before the direct search was stopped'))
            msg += f'; best so far {short(r["value"])}'
        lines.append(msg)

    def small_stage(win_end):
    # 2 + 3 · small cases, describe, build
        if not any(c[0] == 'exhaustive' for c in cands) and spec.kind in ('count', 'max', 'min', 'sum', 'value', 'exists'):
            rec['stages']['small_cases'] = {}
            nps = spec.numeric_params()
            for p in nps:
                for mode in ('others_actual', 'others_small'):
                    if time.time() > win_end: break
                    if mode == 'others_small' and len(nps) == 1: continue
                    seq, skipped = sweep(spec, P, p, mode, min(win_end, time.time() + (win_end - time.time()) / max(1, len(nps))))
                    if len(seq) < 4: continue
                    key = f'{p} | {mode}'
                    entry = dict(values={k: short(v, 60) for k, v in seq.items()}, skipped=skipped)
                    lines.append(f'Small cases, varying {p} ({mode.replace("_", " ")}): ' +
                                 ', '.join(f'{k}: {short(v, 30)}' for k, v in sorted(seq.items())))
                    isbool = all(isinstance(v, bool) for v in seq.values())
                    ds, certs = (describe_bool(seq) if isbool else describe_numeric(seq))
                    blog = None
                    if not ds:
                        lines.append(f'  No description in the library fits. Certificates: ' + '; '.join(certs[:4]))
                        d, blog = (build_bool(seq, certs, deadline=win_end) if isbool
                                   else build_numeric(seq, certs, library, deadline=win_end))
                        lines.append(f'  Witness: {short(blog.get("witness"), 160)}')
                        lines.append(f'  Obligation: {blog.get("obligation")}')
                        lines.append(f'  Build result: {blog.get("result")}' + (f' -> {d.formula}' if d else ''))
                        entry['build'] = dict(blog, attempts=blog['attempts'][-12:])
                        ds = [d] if d else []
                        if d and not isbool:
                            ks, _ = run_of(seq)
                            try:
                                terms = {n: str(d.predict(n)) for n in range(ks[0], ks[0] + 40)}
                                library.append(dict(name=f'{spec.name}:{p}', formula=d.formula, terms=terms))
                            except Exception: pass
                    if ds:
                        d = ds[0]; entry['description'] = dict(family=d.family, formula=d.formula, heldout=d.heldout)
                        lines.append(f'  Description: {d.family}: {d.formula} (checked on {d.heldout} terms it was not fitted to)')
                        if mode == 'others_actual' or all(P[k] <= 3 for k in nps if k != p):
                            try:
                                pv = d.predict(P[p]); entry['prediction'] = short(pv)
                                cands.append(('pattern', pv, f'{d.family} in {p}, {d.heldout} held-out checks: {d.formula}'))
                                lines.append(f'  Prediction at {p} = {P[p]}: {short(pv)}')
                            except Exception as e:
                                lines.append(f'  Prediction at {p} = {P[p]} failed: {e!r}')
                    rec['stages']['small_cases'][key] = entry


    def full_stage(win_end):
        if any(c[0] == 'exhaustive' for c in cands) or spec.kind not in ('max', 'min', 'count', 'exists'): return
        for tag, x in run_full_stage(spec.path, P, win_end, seed):
            if tag == 'cand': cands.append(x)
            elif tag == 'line': lines.append(x)
            elif tag == 'st': rec['stages']['full_size'] = x
    try: subset_opt = spec.kind in ('max', 'min') and isinstance(spec.space(P), Subsets)
    except Exception: subset_opt = False
    if subset_opt: full_stage(end(0.75)); small_stage(end(0.95))
    else: small_stage(end(0.6)); full_stage(end(0.97))

    # 5 · answer
    if cands:
        top = max(STRENGTH[c[0]] for c in cands)
        same = [c for c in cands if STRENGTH[c[0]] == top]
        best = same[0]
        if spec.kind in ('max', 'min') and best[0] in ('search', 'partial'):   # several search results: take the best value
            nums = [c for c in same if isinstance(c[1], (int, float, Fr))]
            if nums: best = (max if spec.kind == 'max' else min)(nums, key=lambda c: c[1])
        if best[0] == 'pattern':          # several sweeps: prefer the answer most of them agree on
            from collections import Counter
            cnt = Counter(str(norm(c[1])) for c in same); top = cnt.most_common(1)[0][0]
            best = next(c for c in same if str(norm(c[1])) == top)
            if len(cnt) > 1: lines.append(f'Note: the patterns disagree: {dict(cnt)}')
        rec.update(answer=norm(best[1]), strength=best[0], how=best[2])
        lines.append(f'ANSWER: {short(best[1])}   [evidence: {best[0]}; {best[2]}]')
    else:
        rec.update(answer=None, strength=None); lines.append('ANSWER: none found')
    shutdown()
    rec['seconds'] = round(time.time() - t0, 1)
    if library_path:
        json.dump(library, open(library_path, 'w'), indent=0)
    return rec, '\n'.join(lines)

def _full_stage_body(spec, P, win_end, rng, emit):
    """Stage 4, run inside its own process so that no call into the encoding can run past the deadline."""
    win_start = time.time()
    win_at = lambda f: win_start + (win_end - win_start) * f
    found_exact = [False]
    _emit = emit
    def emit(tag, x):
        if tag == 'cand' and x[0] == 'exact-structure': found_exact[0] = True
        _emit(tag, x)
# 4 · full size: structure, exact solve, local search
    if not False and spec.kind in ('max', 'min', 'count', 'exists'):
        try: S = spec.space(P)
        except Exception as e: S = None; emit('line', f'Could not build the objects at full size: {e!r}')
        st = {}
        if isinstance(S, Subsets) and S.k is None and spec.kind in ('max', 'min') and size_is_score(spec, P, S, rng):
            direction = monotonicity(spec, P, S, rng, win_at(0.1))
            st['monotone'] = direction
            if (spec.kind, direction) in (('max', 'down'), ('min', 'up')):
                res = cegar(spec, P, S, spec.kind, direction, win_at(0.7), rng)
                st['cegar'] = {k: short(v) for k, v in res.items()}
                emit('line', f'The condition is monotone ({"subsets" if direction == "down" else "supersets"} of valid sets were valid on every sample). '
                             f'Learning constraints from failed candidates: {res.get("rounds")} rounds, {res.get("cuts")} learned constraints, status {res.get("status")}')
                if res.get('status') == 'optimal':
                    emit('cand', ('exact-structure', res['value'], 'exact: no better set satisfies the constraints learned from failures (assumes the monotonicity seen on samples)'))
                    emit('line', f'Exact optimum: {res["value"]} (example {short(res["witness"])})')
                elif res.get('value') is not None:
                    emit('cand', ('search', res['value'], 'best valid set found while learning constraints (optimality not proved)'))
                    emit('line', f'Best valid set while learning: {res["value"]} (optimality not proved)')
        if isinstance(S, Subsets) and not found_exact[0]:
            info = learn_forbidden(spec, P, S, win_at(0.55), rng=rng)
            forb = info.get('forbidden')
            st['probes'] = info.get('probes'); st['note'] = info.get('note')
            if forb is not None:
                good, cex = explain_check(spec, P, S, forb, win_at(0.6), rng)
                sizes = sorted({len(f) for f in forb})
                st['forbidden_sets'] = len(forb); st['sizes'] = sizes; st['explains'] = good
                emit('line', f'Structure: {len(forb)} minimal forbidden sets of sizes {sizes} found by probing the condition; '
                             f'explanation {"holds on all samples" if good else "fails, counterexample " + short(cex)}')
                if good:
                    sis = size_is_score(spec, P, S, rng) if spec.kind in ('max', 'min') else True
                    res = cpsat(spec, P, S, forb, spec.kind, max(1, win_end - time.time()), sis)
                    st['exact'] = {k: short(v) for k, v in res.items()}
                    if res.get('status') in ('optimal', 'done') and res.get('value') is not None:
                        emit('cand', ('exact-structure', res['value'], 'exact solver on the learned structure'))
                        emit('line', f'Exact solve on the learned structure: {short(res["value"])} ({res["status"]})')
                    elif res.get('value') is not None:
                        emit('cand', ('search', res['value'], f'exact solver stopped early (bound {res.get("bound")})'))
                        emit('line', f'Exact solve stopped early: best {res["value"]}, bound {res.get("bound")}')
                    else:
                        emit('line', f'Exact solve: {res.get("status")} {res.get("note", "")}')
        if spec.kind in ('max', 'min') and S is not None and not found_exact[0]:
            ls = local_search(spec, P, S, spec.kind, win_end, rng)
            st['local_search'] = dict(value=short(ls['value']), restarts=ls['restarts'])
            if ls['value'] is not None:
                emit('cand', ('search', ls['value'], 'local search on the typed objects'))
                emit('line', f'Local search: best {short(ls["value"])} (example {short(ls["witness"])})')
        emit('st', st)




def _full_child(path, P, win_end, seed, conn):
    try:
        spec = Spec(path)
        _full_stage_body(spec, P, win_end, random.Random(seed), lambda tag, x: conn.send((tag, x)))
    except Exception as e:
        try: conn.send(('line', f'Full-size stage stopped with an error: {e!r}'[:300]))
        except Exception: pass
    try: conn.send(('done', None))
    except Exception: pass

def run_full_stage(path, P, win_end, seed):
    """Run stage 4 in a separate process; collect what it reports until it finishes or its window closes."""
    import multiprocessing as mp
    ctx = mp.get_context('spawn'); a, b = ctx.Pipe()
    pr = ctx.Process(target=_full_child, args=(path, P, win_end, seed, b), daemon=True); pr.start(); b.close()
    got = []
    while True:
        left = win_end + 2 - time.time()
        if left <= 0: break
        if a.poll(min(left, 0.5)):
            try: msg = a.recv()
            except EOFError: break
            if msg[0] == 'done': break
            got.append(msg)
        elif not pr.is_alive(): break
    if pr.is_alive():
        pr.kill(); got.append(('line', 'Full-size stage stopped at the end of its time window.'))
    pr.join(1)
    return got

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('encoding'); ap.add_argument('--budget', type=float, default=600)
    ap.add_argument('--library'); ap.add_argument('--out'); ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    rec, text = solve(a.encoding, a.budget, a.library, a.seed)
    print(text)
    if a.out:
        json.dump(rec, open(a.out, 'w'), indent=1, default=str)
        open(os.path.splitext(a.out)[0] + '.txt', 'w').write(text + '\n')

if __name__ == '__main__': main()
