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
from . import terms as TM
from . import spaces as SP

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
    if path and os.path.exists(path): return json.load(open(path, encoding='utf-8'))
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
    try:
        if spec.kind != 'value': spec.space(spec.params)
    except Exception: pass
    for nt in getattr(spec, 'notes', []): lines.append('Reading the term: ' + nt)
    if spec.outside:
        rec.update(answer=None, strength=None, outside=spec.outside)
        lines.append(f'The problem is outside the solver format: {spec.outside}')
        return rec, '\n'.join(lines)
    errs = spec.problems()
    if errs:
        rec.update(answer=None, strength=None, format_errors=errs)
        lines.append('The encoding does not fit the format: ' + '; '.join(errs)); return rec, '\n'.join(lines)
    P = spec.params; library = load_library(library_path)
    def op_rec(op):
        # self-application: every operation keeps its own record (attempts, payoffs); one that never pays is demoted
        ops = next((e for e in library if e.get('level') == 'ops'), None)
        if ops is None: ops = dict(level='ops', origin='ops', record={}); library.append(ops)
        r = ops['record'].setdefault(op, dict(attempts=0, payoffs=0))
        r['demoted'] = r['attempts'] >= 6 and r['payoffs'] == 0
        return r
    def grow_language(verb_name, origin, composition):
        # the V76 open problem: a construction that worked becomes a named verb of the engine's own language
        e = next((x for x in library if x.get('level') == 'verb' and x.get('name') == verb_name), None)
        if e is None:
            library.append(dict(level='verb', name=verb_name, origin=origin, composition=composition, uses=1))
            lines.append(f'Language: new verb "{verb_name}" added, from {origin} ({composition})')
        else: e['uses'] = e.get('uses', 0) + 1
    def certificate(where, why):
        # failed naming is recorded as a certificate, so that later runs know what did not fit and why
        library.append(dict(level='certificate', origin=where, why=str(why)[:300]))
    cands = []    # (strength, value, how)
    end = lambda share: t0 + budget * share

    # 0 · unbounded or real objects (V106): symmetry, ordering by score, pruning, grids and polynomial certificates
    from .unbounded import stage as unbounded_stage
    ulog = []
    u = unbounded_stage(spec, P, end(0.9), ulog)
    lines.extend(ulog)
    if u is not None:
        cands.append(u); lines.append(f'ANSWER: {short(u[1])}   [evidence: {u[0]}; {u[2]}]')
        rec.update(answer=norm(u[1]), strength=u[0], how=u[2], seconds=round(time.time() - t0, 1))
        if library_path: json.dump(library, open(library_path, 'w', encoding='utf-8'), indent=0)
        return rec, '\n'.join(lines)
    if ulog:
        rec.update(answer=None, strength=None); lines.append('ANSWER: none found'); return rec, '\n'.join(lines)

    # 1 · direct
    # V110: direct evaluation's share is no longer fixed. Interleaved searches of unbounded quantifiers (V108) get half
    # the budget; otherwise the share follows the engine's record of how often direct evaluation paid
    try:
        from .unbsearch import has_unbounded_inner
        unb = getattr(spec, 'cond_term', None) is not None and has_unbounded_inner(spec.cond_term)
    except Exception: unb = False
    dr = op_rec('direct'); dshare = 0.5 if unb else min(0.35, max(0.1, 0.2 * (1 + dr['payoffs']) / (1 + 0.5 * dr['attempts'])))
    r = answer(spec, P, budget * dshare)
    rec['stages']['direct'] = {k: short(v) for k, v in r.items() if k not in ('trace',)}
    if r['status'] == 'done':
        if r.get('assumptions'):
            cands.append(('exact-structure', r['value'], 'evaluated at the stated size, with a stop rule checked on samples: ' + '; '.join(r['assumptions'])))
        else:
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
            msg += ' (a partial count: it is the answer only if no solutions lie beyond the searched range, which the solver has not proved)'
        if spec.kind in ('max', 'min') and r.get('value') is not None:
            cands.append(('partial', r['value'], 'best found before the direct search was stopped' +
                          (f' ({r["open"]} smaller cases still open: not ruled out)' if r.get('open') else '')))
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
                    ds, certs = [], []
                    if not isbool:          # first: a defining relation built from verbs (no hand-written families)
                        from .verbs import describe_by_linear_relation
                        from .describe import Desc
                        lr = describe_by_linear_relation(seq, min(win_end, time.time() + 10))
                        if lr:
                            text, pred, npieces, checks = lr
                            ds = [Desc('relation from verbs', text, pred, npieces, npieces, checks)]
                            # naming a sequence: the relation is its definition; its terms become usable by later builds
                            nm = f'{spec.name}:{p}'
                            if not any(e.get('name') == nm for e in library):
                                ks0 = min(seq)
                                try:
                                    terms = {n: str(pred(n)) for n in range(ks0, ks0 + 40)}
                                    library.append(dict(name=nm, formula=text, terms=terms, kind='named sequence',
                                                        definition=f'the sequence fixed by {text} and its first terms'))
                                    lines.append(f'  Named sequence {nm}: defined by its relation; stored with 40 terms')
                                except Exception: pass
                    if not ds and not isbool and any(e.get('level') == 'verb' and e.get('plan') for e in library):
                        from .build import describe_with_learned
                        lw = describe_with_learned(seq, library, lambda q, dl: describe_by_linear_relation(q, dl), min(win_end, time.time() + 10))
                        if lw:
                            ds = [Desc('learned verb', f'{lw[0]}, then {lw[2]}', lw[1], 2, 2, 2)]
                            lines.append(f'  Described with a verb the engine learned earlier: {lw[0]}')
                    if not ds and not isbool:
                        from .conjecture import conjecture
                        cj = conjecture(seq, library, min(win_end, time.time() + 5), lines)
                        if cj: ds = [Desc('conjecture from named sequences', cj[0], cj[1], 2, 2, 2)]
                    if not ds and os.environ.get('PSOLVE_FAMILIES', '0') == '1':
                        ds, certs = (describe_bool(seq) if isbool else describe_numeric(seq))
                    blog = None
                    if not ds:
                        lines.append(f'  No description in the library fits. Certificates: ' + '; '.join(certs[:4]))
                        bdl = win_end if not op_rec('build').get('demoted') else time.time() + (win_end - time.time()) * 0.5
                        d, blog = (build_bool(seq, certs, deadline=bdl) if isbool
                                   else build_numeric(seq, certs, library, deadline=bdl))
                        lines.append(f'  Witness: {short(blog.get("witness"), 160)}')
                        lines.append(f'  Obligation: {blog.get("obligation")}')
                        lines.append(f'  Build result: {blog.get("result")}' + (f' -> {d.formula}' if d else ''))
                        entry['build'] = dict(blog, attempts=blog['attempts'][-12:])
                        ds = [d] if d else []
                        if d and blog.get('plan'):
                            grow_language(' then '.join(blog['plan']), f'a failed description of {spec.name}:{p} (witness {short(blog.get("witness"), 80)})',
                                          'built from the grammar for the obligation, checked on held-out terms')
                            for e in library:
                                if e.get('level') == 'verb' and e.get('name') == ' then '.join(blog['plan']): e['plan'] = blog['plan']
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
        for tag, x in run_full_stage(spec.path, P, win_end, seed, library):
            if tag == 'cand': cands.append(x)
            elif tag == 'line': lines.append(x)
            elif tag == 'st': rec['stages']['full_size'] = x
            elif tag == 'certificate':
                library.append(dict(level='certificate', origin=x[0], why=str(x[1])[:300]))
            elif tag == 'misfit':
                for e in library:
                    if e.get('origin') == x: e['misfits'] = e.get('misfits', 0) + 1
            elif tag == 'named':
                rec.setdefault('named_objects', []).append(x)
                if x.get('procedure') and not x.get('reused_from'):     # store the procedure that paid, with its origin
                    entry = dict(procedure=x['procedure'], origin=x['name'], definition=x['definition'],
                                 payoff=1 if x.get('status') == 'optimal' else 0, template=x.get('template'),
                                 index=x.get('index'), composition=x.get('composition'), level=1,
                                 promotion=x.get('promotion'), type=x.get('type'))
                    lines.extend(abstract_level2(entry, library))
                    library.append(entry)
                elif x.get('reused_from'):
                    for e in library:
                        if e.get('origin') == x['reused_from']: e['uses'] = e.get('uses', 0) + 1
                    # the reused procedure produced this problem's own named family: record it, and compare (level 2)
                    if not any(e.get('origin') == x['name'] for e in library):
                        entry = dict(procedure=x['procedure'], origin=x['name'], definition=x['definition'], payoff=0,
                                     template=x.get('template'), index=x.get('index'), composition=x.get('composition'),
                                     level=1, built_by=x['reused_from'])
                        lines.extend(abstract_level2(entry, library))
                        library.append(entry)
    try: space_kind = type(spec.space(P)).__name__
    except Exception: space_kind = '?'
    # self-application: the order of the two stages and their time shares come from the engine's own record of which
    # stage produced the answers it kept on earlier problems of the same kind and space (prior: one win each way,
    # tilted by the V104 default so that an empty record reproduces V104's schedule).
    key = f'{spec.kind}/{space_kind}'
    sched = next((e for e in library if e.get('level') == 'schedule' and e.get('key') == key), None)
    if sched is None:
        default_full = spec.kind in ('max', 'min') and space_kind == 'Subsets'
        sched = dict(level='schedule', key=key, origin='schedule:' + key,
                     wins={'full': 3.0 if default_full else 1.0, 'small': 1.0 if default_full else 1.5})
        library.append(sched)
    w = sched['wins']; first = 'full' if w['full'] > w['small'] else 'small'
    share = min(0.8, max(0.5, w[first] / (w['full'] + w['small'])))
    marks = {}
    def witness_stage(until):
        # V107: name the witnesses (optimal small objects), scale the named template, bound the answer with it
        if spec.kind not in ('min', 'max') or any(c[0] in ('exhaustive', 'exact-structure') for c in cands): return
        try: Sx = spec.space(P)
        except Exception: return
        if not isinstance(Sx, (Subsets, SP.Functions)): return
        if op_rec('witness naming').get('demoted'): until = time.time() + (until - time.time()) * 0.5
        from .witness import stage as wstage
        from .verbs import describe_by_linear_relation
        op_rec('witness naming')['attempts'] += 1
        for p in spec.numeric_params():
            wlog = []
            r = wstage(spec, P, p, until, wlog, lambda seq, dl: describe_by_linear_relation(seq, dl))
            lines.extend(wlog)
            if r:
                cand, obj = r; cands.append(cand)
                obj.update(origin=obj['name'], level=1, procedure='witness template')
                library.append(obj)
                grow_language('scale a named witness template', f'witness naming of {obj["name"]}',
                              'collect optimal small objects . compare (anti-unify, coordinates affine in the size) . name . restrict(size := N) . evaluate . describe the scores')
                break
            else:
                certificate(f'{spec.name}:witness[{p}]', wlog[-1] if wlog else 'no witnesses')

    def run_stage(which, until):
        n0 = len(cands)
        if which == 'full': full_stage(until)
        else:
            try: Sx = spec.space(P)
            except Exception: Sx = None
            if spec.kind in ('min', 'max') and isinstance(Sx, (Subsets, SP.Functions)):
                cut = until - (until - time.time()) * 0.3
                small_stage(cut); witness_stage(until)
            else: small_stage(until)
        marks[which] = (n0, len(cands))
    if first == 'full': run_stage('full', end(share)); run_stage('small', end(0.91))
    else: run_stage('small', end(share)); run_stage('full', end(0.91))
    # V109 · necessary information and naming anything: sufficient summaries, indispensable conditions, invariants
    from .concepts import stage as concept_stage, name_anything
    clog = []
    try: concept_stage(spec, P, min(end(0.97), time.time() + 20), library, clog)
    except Exception as e: clog.append(f'Necessary information: stopped by an error {e!r}'[:200])
    # V110 · reformulation: the named ideas restate the problem, which is searched again
    from . import reformulate as RF
    rlog = []
    nps_ = spec.numeric_params()
    if nps_ and spec.kind in ('count', 'max', 'min', 'exists', 'forall'):
        try:
            if not any(c[0] == 'exhaustive' for c in cands):
                v = RF.drop_redundant(spec, P, nps_[0], library, min(end(0.985), time.time() + 6), rlog)
                if v is not None:
                    r2 = RF._answer_small(v, P, end(0.99), cap=10 ** 7)
                    if r2 is not None:
                        cands.append(('pattern', r2[0], 'evaluated exactly in a restated form (redundant conditions dropped); the restated '
                                                        'form agreed with the original on every small case checked'))
            RF.summary_table(spec, P, nps_[0], library, min(end(0.99), time.time() + 4), rlog)
            cands.extend(RF.template_candidates(spec, P, nps_[0], library, min(end(0.995), time.time() + 3), rlog))
        except Exception as e:
            rlog.append(f'Reformulation stopped: {e!r}'[:200])
    clog.extend(rlog)
    if clog: lines.append('Ideas named from necessary information:'); lines.extend('  ' + l for l in clog)
    if getattr(spec, 'term', None) is not None:          # names given in the encoding itself
        for u in TM.walk(spec.term):
            if u.op == 'named':
                name_anything(library, f'{spec.name}: {u.args[0].args[0]}', 'named in the encoding', TM.show(u.args[1])[:200], origin=spec.name, type='Term')
    lines.append(f'Schedule ({key}): {first} stage first with {share:.0%} of the time, from the record {w}')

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
        # self-application: credit the operation that produced the kept answer; count the operations that ran
        OPKEYS = [('direct', 'Direct evaluation'), ('verbs relation', 'relation from verbs'), ('families', 'No description in the library fits'),
                  ('build', 'Build result'), ('witness naming', 'Witness naming'), ('local search', 'local search'),
                  ('probing', 'Probing:'), ('naming', 'Named object'), ('cegar', 'Learning constraints'),
                  ('necessary information', 'Ideas named from necessary information'), ('reformulation', 'Reformulation'),
                  ('conjecture', 'Conjecture')]
        text = '\n'.join(lines)
        for op, key in OPKEYS:
            if key in text and op != 'witness naming': op_rec(op)['attempts'] += 1
        h = best[2]
        paid = ('reformulation' if 'restated form' in h or 'named template' in h else 'conjecture' if 'conjecture' in h else
                'direct' if 'evaluated exhaustively' in h else 'witness naming' if 'witness template' in h else
                'verbs relation' if 'relation from verbs' in h else 'build' if ' then ' in h else
                'cegar' if 'learned from failures' in h or 'learning constraints' in h else 'probing' if 'probing' in h else
                'local search' if 'local search' in h else 'families' if best[0] == 'pattern' else None)
        if paid: op_rec(paid)['payoffs'] += 1
        steps = sorted({op for op, key in OPKEYS if key in text}, key=lambda op: text.find(dict(OPKEYS)[op]))
        # necessary information applied to the engine itself: which of its steps supported the kept answer? A step
        # whose result is the only support is indispensable for this answer; steps that ran without support are not
        def op_of(c):
            h = c[2]
            return ('direct' if 'evaluated' in h else 'witness naming' if 'witness template' in h else
                    'verbs relation' if 'relation from verbs' in h else 'build' if ' then ' in h else
                    'cegar' if 'learned from failures' in h or 'learning constraints' in h else 'probing' if 'probing' in h else
                    'local search' if 'local search' in h else 'unbounded' if 'level search' in h or 'sum-of-squares' in h else 'families')
        support = sorted({op_of(c) for c in cands if str(norm(c[1])) == str(norm(best[1]))})
        indisp = support if len(support) == 1 else []
        for op in steps:
            if op not in support and op != 'direct': op_rec(op)['unsupporting'] = op_rec(op).get('unsupporting', 0) + 1
        lines.append(f'Self-record: the answer was supported by {support}' + (f'; indispensable step: {indisp[0]}' if indisp else '; no single step was indispensable'))
        library.append(dict(level='trace', origin=f'trace:{spec.name}', key=f'{spec.kind}/{space_kind}', steps=steps, paid=paid,
                            supported_by=support, indispensable=indisp))
        lines.extend(name_procedures(library))
        ops = next((e for e in library if e.get('level') == 'ops'), None)
        if ops:
            never = [o for o, r in ops['record'].items() if r['attempts'] >= 6 and r['payoffs'] == 0]
            if never: lines.append('Self-record: operations that have never paid in 6+ attempts (given less time): ' + ', '.join(never))
        bi = next(i for i, c in enumerate(cands) if c is best)
        for which, (a, b) in marks.items():          # credit the stage that produced the kept answer, by its strength
            if a <= bi < b: w[which] = round(w[which] + STRENGTH[best[0]] / max(STRENGTH.values()), 3)
        lines.append(f'ANSWER: {short(best[1])}   [evidence: {best[0]}; {best[2]}]')
    else:
        rec.update(answer=None, strength=None); lines.append('ANSWER: none found')
    mine = sorted([e for e in library if e.get('level') == 'name' and e.get('origin') == spec.name], key=lambda e: -e.get('score', 0))
    if mine: lines.append('Named in this run (ranked by compression): ' + '; '.join(f'{e["name"].split(": ", 1)[-1]} [{e["kind"]}, score {e["score"]}]' for e in mine[:6]))
    shutdown()
    rec['seconds'] = round(time.time() - t0, 1)
    if library_path:
        json.dump(library, open(library_path, 'w', encoding='utf-8'), indent=0)
    return rec, '\n'.join(lines)

def _lcs(a, b):
    T = [[[] for _ in range(len(b) + 1)] for _ in range(len(a) + 1)]
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            T[i][j] = [a[i]] + T[i + 1][j + 1] if a[i] == b[j] else max(T[i + 1][j], T[i][j + 1], key=len)
    return T[0][0]

def name_procedures(library):
    """Self-application: the engine's own traces are data. When two problems were solved by step sequences that
    share a common pattern (anti-unification of the step lists: their longest common subsequence, ending in the step
    that paid), the pattern is named as a procedure, with its instances."""
    out = []; traces = [e for e in library if e.get('level') == 'trace' and e.get('paid')]
    if len(traces) < 2: return out
    new = traces[-1]
    for old in traces[:-1]:
        if old['paid'] != new['paid'] or old['origin'] == new['origin']: continue
        pat = _lcs(old['steps'], new['steps'])
        if new['paid'] not in pat: continue
        pat = pat[:pat.index(new['paid']) + 1]              # the pattern up to the step that paid
        if len(pat) < 2: continue
        nm = 'procedure: ' + ' -> '.join(pat)
        e = next((x for x in library if x.get('level') == 'procedure' and x.get('name') == nm), None)
        if e is None:
            e = dict(level='procedure', name=nm, origin=nm, steps=pat, instances=[], type='Op(Problem -> Answer)'); library.append(e)
            from .concepts import name_anything
            name_anything(library, nm, 'procedure', ' -> '.join(pat), origin='the engine\'s own traces', type='Op(Problem -> Answer)', facts=2, size=len(pat))
            out.append(f'Self-application: named "{nm}" from the traces of {old["origin"][6:]} and {new["origin"][6:]}')
        for o in (old['origin'][6:], new['origin'][6:]):
            if o not in e['instances']: e['instances'].append(o)
        break
    return out

def _type_of(nm):
    if nm.get('kind') == 'requirement family': return f'Func({nm.get("index")}: ground, Set(ground))'
    if nm.get('kind') == 'forbidden family': return f'Rel({", ".join(nm.get("index") or [])}: ground)'
    return 'Term'

def abstract_level2(entry, library):
    """Level 2: compare a newly named family with the named families of other problems (anti-unification after
    simplification). A shared template with holes becomes a named level-2 object listing its instances."""
    from . import termverbs as V, terms as TM
    out = []
    if entry.get('template') is None or entry.get('procedure') != 'requirement family': return out
    try: mine = V.family_term(entry['index'], 'ground', entry['template'])
    except Exception: return out
    for other in [e for e in library if e.get('level') == 1 and e.get('procedure') == entry['procedure'] and e.get('template')]:
        if other['origin'].split(':')[0] == entry['origin'].split(':')[0]: continue
        try:
            theirs = V.family_term(other['index'], 'ground', other['template'])
            T, holes, frac = V.compare(mine, theirs, free_a=(entry['index'], '__e', 'ground'), free_b=(other['index'], '__e', 'ground'))
        except Exception: continue
        if T.op == 'hole': continue                      # nothing shared at the top: no common abstraction
        shape = TM.show(T)
        l2 = next((e for e in library if e.get('level') == 2 and e.get('shape') == shape), None)
        if l2 is None:
            l2 = dict(level=2, shape=shape, procedure=entry['procedure'], instances=[other['origin']],
                      procedure_name='hitting set over an incidence relation: choose at least one element from every set '
                                     'of a family {e : R(e, i)}, one set per index i' if entry['procedure'] == 'requirement family' else None,
                      type='Op(Rel(ground, index) -> Problem)',
                      name='family of sets defined by a relation R(x, i)' if len(holes) == 1 else f'abstract family ({len(holes)} holes)',
                      origin='level2:' + shape)
            library.append(l2)
        if entry['origin'] not in l2['instances']: l2['instances'].append(entry['origin'])
        out.append(f'Level 2: {entry["origin"]} and {other["origin"]} share the template {shape}; '
                   f'named "{l2["name"]}", now with instances {l2["instances"]}')
    return out

def _try_ok(spec, x, P):
    try: return bool(spec.holds(frozenset(x), P))
    except Exception: return False

def _full_stage_body(spec, P, win_end, rng, emit, library=()):
    """Stage 4, run inside its own process so that no call into the encoding can run past the deadline.
    The operations cooperate: local search supplies a valid set, probing supplies constraints, and the learning
    loop starts from both."""
    win_start = time.time()
    win_at = lambda f: win_start + (win_end - win_start) * f
    st = {}
    try: S = spec.space(P)
    except Exception as e:
        emit('line', f'Could not build the objects at full size: {e!r}'); return
    kind = spec.kind
    subset_free = isinstance(S, Subsets) and S.k is None
    sis = size_is_score(spec, P, S, rng) if kind in ('max', 'min') else True
    incumbent = None
    # (a) a quick local search, for a valid set to start from
    if kind in ('max', 'min'):
        ls = local_search(spec, P, S, kind, win_at(0.15), rng)
        st['quick_local_search'] = dict(value=short(ls['value']))
        if ls['value'] is not None:
            incumbent = ls['witness']; emit('cand', ('search', ls['value'], 'local search on the typed objects'))
            emit('line', f'Quick local search: {short(ls["value"])}')
    # (b) direction of the condition, and probing of small sets for forbidden configurations
    direction = monotonicity(spec, P, S, rng, win_at(0.2)) if subset_free else None
    st['monotone'] = direction
    forb = None
    if isinstance(S, Subsets) and (direction == 'down' or kind in ('count', 'exists') or S.k is not None):
        info = learn_forbidden(spec, P, S, win_at(0.45), max_size=4, rng=rng)
        forb = info.get('forbidden'); st['probes'] = info.get('probes')
        if forb is not None:
            good, cex = explain_check(spec, P, S, forb, win_at(0.5), rng)
            st['forbidden_sets'] = len(forb); st['explains'] = good
            emit('line', f'Probing: {len(forb)} minimal forbidden sets of sizes {sorted({len(f) for f in forb})} '
                         f'(complete up to size {info.get("max_size_probed")}); they {"explain" if good else "do not fully explain"} the condition on samples')
            if good and getattr(spec, 'term', None) is not None:      # name what probing found, as for learned facts
                from .naming import name_family
                plog = []
                t1 = time.time()
                nm = name_family(spec, P, S, [('not_all', F) for F in forb[:60]], lambda x: _try_ok(spec, x, P), win_at(0.55), plog)
                if nm:
                    gen = time.time() - t1; probe = t1 - win_start
                    nm['promotion'] = dict(learn_seconds=round(probe, 3), facts_learned=len(forb), generate_seconds=round(gen, 3),
                                           instances=len(nm['instances']), promoted=gen < probe)
                else:
                    emit('certificate', (f'{spec.name}:naming from probing', plog[-1] if plog else 'no anchor matched'))
                for l in plog: emit('line', 'Naming: ' + l)
                if nm:
                    emit('line', f'Named object {nm["name"]} ({nm["kind"]}) from the probed sets: {nm["definition"]}; evidence {nm["evidence"]}')
                    emit('named', dict(name=nm['name'], kind=nm['kind'], definition=nm['definition'], evidence=nm['evidence'],
                                       procedure=nm['kind'], status='named from probing', template=nm.get('template'),
                                       index=nm.get('index'), composition=nm.get('composition'),
                                       promotion=nm.get('promotion'), type=_type_of(nm)))
            if good and (kind in ('count', 'exists') or not subset_free):
                res = cpsat(spec, P, S, forb, kind, max(1, win_at(0.95) - time.time()), sis)
                st['exact'] = {k: short(v) for k, v in res.items()}
                if res.get('status') in ('optimal', 'done') and res.get('value') is not None:
                    emit('cand', ('exact-structure', res['value'], 'exact solver on the structure learned by probing (it explained every sample)'))
                    emit('line', f'Exact solve on the learned structure: {short(res["value"])}')
                    emit('st', st); return
    # (c) learn the rest of the constraints from failed candidates, starting from the probed ones and the incumbent
    if subset_free and kind in ('max', 'min') and sis and (kind, direction) in (('max', 'down'), ('min', 'up')):
        seed = [('not_all', f) for f in (forb or [])] if direction == 'down' else []
        name_log = []
        hook = None
        if getattr(spec, 'term', None) is not None:
            from .naming import name_family
            okf = lambda x: _try_ok(spec, x, P)
            cg_start = time.time()
            def hook(cuts):
                # promotion rule, measured: the named family becomes an operation (and is offered to later problems)
                # only if generating its instances cost less than learning them one failure at a time
                t1 = time.time()
                r = name_family(spec, P, S, cuts, okf, min(win_at(0.92), time.time() + (win_end - win_start) * 0.25), name_log)
                t2 = time.time()
                if r:
                    learn = t1 - cg_start; gen = t2 - t1
                    per_fact = learn / max(1, len(cuts))
                    r['promotion'] = dict(learn_seconds=round(learn, 3), facts_learned=len(cuts), generate_seconds=round(gen, 3),
                                          instances=len(r['instances']),
                                          promoted=gen < per_fact * len(r['instances']))
                else:
                    emit('certificate', (f'{spec.name}:naming', name_log[-1] if name_log else 'no anchor matched'))
                return r
        reused = None
        if getattr(spec, 'term', None) is not None:
            from .naming import apply_procedure
            want = 'requirement family' if direction == 'up' else 'forbidden family'
            # procedures ordered by their own record: proofs they enabled and uses, less the times they did not fit
            procs = [e for e in library if e.get('procedure') == want and e.get('level') == 1 and not e.get('built_by')
                     and ((e.get('promotion') or {}).get('promoted', True) or e.get('payoff', 0) > 0)]
            # level 2 used for matching: if this problem's own family has the shape of a stored level-2 object,
            # the procedures of that object's instances are tried first (transport through the shared template)
            first = set()
            try:
                from .naming import anchors_up, template_up
                from . import termverbs as V
                for v, D, body in anchors_up(spec)[:2]:
                    idx, Tn, _ = template_up(spec, P, list(S.ground), v, D, body)
                    mine = V.family_term(v, 'ground', Tn.template)
                    for l2 in [e for e in library if e.get('level') == 2]:
                        for inst in l2['instances']:
                            other = next((e for e in library if e.get('origin') == inst and e.get('template')), None)
                            if not other: continue
                            Tm, holes, _ = V.compare(mine, V.family_term(other['index'], 'ground', other['template']),
                                                     free_a=(v, '__e', 'ground'), free_b=(other['index'], '__e', 'ground'))
                            if TM.show(Tm) == l2['shape']:
                                first.update(l2['instances'])
                                emit('line', f'Level 2: this problem\'s family {TM.show(mine)[:80]} matches "{l2["name"]}" '
                                             f'(shape {l2["shape"]}); its instances\' procedures are tried first')
                                break
                    if first: break
            except Exception:
                pass
            for proc in sorted(procs, key=lambda e: (e['origin'] not in first, -(2 * e.get('payoff', 0) + e.get('uses', 0) - e.get('misfits', 0)))):
                reused = apply_procedure(spec, P, S, proc, lambda x: _try_ok(spec, x, P), win_at(0.4), name_log)
                if reused: break
                emit('misfit', proc['origin'])
        if reused:
            seed = seed + [c for c in reused['instances'] if c not in set(seed)]
            emit('named', dict(name=reused['name'], kind=reused['kind'], definition=reused['definition'],
                               evidence=reused['evidence'], reused_from=reused['reused_from'],
                               procedure=reused['kind'], template=reused.get('template'), index=reused.get('index'),
                               composition=reused.get('composition')))
            hook = None
        res = cegar(spec, P, S, kind, direction, win_at(0.92), rng, seed_cuts=seed, incumbent=incumbent, on_cuts=hook)
        if reused and res.get('named') is None: res['named_reused'] = reused
        for l in name_log: emit('line', 'Naming: ' + l)
        if res.get('named'):
            nm = res['named']
            emit('line', f'Named object {nm["name"]} ({nm["kind"]}): {nm["definition"]}; evidence {nm["evidence"]}. '
                         f'It was used as an operation that generated all {len(nm["instances"])} constraints at once.')
            emit('named', dict(name=nm['name'], kind=nm['kind'], definition=nm['definition'], evidence=nm['evidence'],
                               procedure=nm['kind'], rounds=res.get('rounds'), status=res.get('status'),
                               template=nm.get('template'), index=nm.get('index'), composition=nm.get('composition'),
                               promotion=nm.get('promotion'), type=_type_of(nm)))
            if nm.get('promotion'):
                pr = nm['promotion']
                emit('line', f'Promotion rule: learning cost {pr["learn_seconds"]} s for {pr["facts_learned"]} facts; generating '
                             f'{pr["instances"]} instances cost {pr["generate_seconds"]} s; ' + ('promoted to an operation' if pr['promoted'] else 'not promoted'))
        st['cegar'] = {k: short(v) for k, v in res.items()}
        emit('line', f'The condition is monotone ({"subsets" if direction == "down" else "supersets"} of valid sets stayed valid on every sample). '
                     f'Learning constraints from failed candidates: {res.get("rounds")} rounds, {res.get("cuts")} constraints, status {res.get("status")}')
        if res.get('status') == 'optimal':
            emit('cand', ('exact-structure', res['value'], 'exact: no better set satisfies the constraints learned from failures (assumes the monotonicity seen on samples)'))
            emit('line', f'Exact optimum: {res["value"]} (example {short(res["witness"])})')
            emit('st', st); return
        if res.get('value') is not None:
            emit('cand', ('search', res['value'], 'best valid set found while learning constraints (optimality not proved)'))
            emit('line', f'Best valid set while learning: {res["value"]} (optimality not proved)')
    # (d) whatever time is left: more local search
    if kind in ('max', 'min'):
        ls = local_search(spec, P, S, kind, win_end - 0.5, rng)
        if ls['value'] is not None:
            emit('cand', ('search', ls['value'], 'local search on the typed objects'))
            emit('line', f'Local search: best {short(ls["value"])} (example {short(ls["witness"])})')
    emit('st', st)

def _full_child(path, P, win_end, seed, conn, library=()):
    try:
        spec = Spec(path)
        _full_stage_body(spec, P, win_end, random.Random(seed), lambda tag, x: conn.send((tag, x)), library)
    except Exception as e:
        try: conn.send(('line', f'Full-size stage stopped with an error: {e!r}'[:300]))
        except Exception: pass
    try: conn.send(('done', None))
    except Exception: pass

def run_full_stage(path, P, win_end, seed, library=()):
    """Run stage 4 in a separate process; collect what it reports until it finishes or its window closes."""
    import multiprocessing as mp
    ctx = mp.get_context('spawn'); a, b = ctx.Pipe()
    pr = ctx.Process(target=_full_child, args=(path, P, win_end, seed, b, list(library)), daemon=True); pr.start(); b.close()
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
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(); ap.add_argument('encoding'); ap.add_argument('--budget', type=float, default=600)
    ap.add_argument('--library'); ap.add_argument('--out'); ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    rec, text = solve(a.encoding, a.budget, a.library, a.seed)
    print(text)
    if a.out:
        json.dump(rec, open(a.out, 'w', encoding='utf-8'), indent=1, default=str)
        open(os.path.splitext(a.out)[0] + '.txt', 'w', encoding='utf-8').write(text + '\n')

if __name__ == '__main__': main()
