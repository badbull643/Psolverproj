"""Development runner (track S): solve each development problem individually and score it against answer.json.
Usage: python dev_run.py ENCODINGS_DIR DEV_DIR OUT_DIR [--budget 60] [--only O01,O02]
Answers are read only here, after the solver has finished, and only for scoring."""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subprocess
HERE = os.path.dirname(os.path.abspath(__file__))

def solve_guarded(enc, budget, lib, outdir, pid):
    """Run the solver as its own command, killed if it overruns its budget by more than a minute."""
    out = os.path.join(outdir, pid + '.solver.json')
    cmd = [sys.executable, '-m', 'psolve.run', enc, '--budget', str(budget), '--library', lib, '--out', out]
    try:
        subprocess.run(cmd, cwd=HERE, timeout=budget + 60, capture_output=True)
    except subprocess.TimeoutExpired:
        pass
    if os.path.exists(out):
        rec = json.load(open(out, encoding='utf-8')); text = open(os.path.splitext(out)[0] + '.txt').read()
        return rec, text
    return dict(problem=pid, answer=None, strength=None, killed=True, seconds=budget + 60), 'The solver was stopped by the watchdog.'


def same(a, b):
    if isinstance(b, bool) or isinstance(a, bool): return a is b or a == b
    if isinstance(b, list): return isinstance(a, list) and [str(x) for x in a] == [str(x) for x in b]
    try: return str(a) == str(b) or float(a) == float(b)
    except Exception: return False

def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(); ap.add_argument('enc'); ap.add_argument('dev'); ap.add_argument('out')
    ap.add_argument('--budget', type=float, default=60); ap.add_argument('--only', default='')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    ids = sorted(f[:-3] for f in os.listdir(a.enc) if f.endswith('.py'))
    if a.only: ids = [i for i in ids if i in a.only.split(',')]
    lib = os.path.join(a.out, 'library.json')
    if os.path.exists(lib): os.remove(lib)
    rows = []
    for pid in ids:
        rec, text = solve_guarded(os.path.join(a.enc, pid + '.py'), a.budget, lib, a.out, pid)
        truth = json.load(open(os.path.join(a.dev, pid, 'answer.json')))['answer']
        rec['correct'] = same(rec.get('answer'), truth)
        json.dump(rec, open(os.path.join(a.out, pid + '.json'), 'w', encoding='utf-8'), indent=1, default=str)
        open(os.path.join(a.out, pid + '.txt'), 'w', encoding='utf-8').write(text + '\n')
        rows.append((pid, rec['correct'], rec.get('answer'), rec.get('strength'), rec.get('seconds'), rec.get('outside') or ''))
        print(f"{pid} {'RIGHT' if rec['correct'] else 'wrong'} answer={str(rec.get('answer'))[:40]} evidence={rec.get('strength')} {rec.get('seconds')}s {rec.get('outside') or ''}", flush=True)
    right = sum(r[1] for r in rows)
    print(f'TOTAL {right}/{len(rows)} correct')
    json.dump(rows, open(os.path.join(a.out, 'summary.json'), 'w', encoding='utf-8'), indent=1, default=str)


if __name__ == '__main__':
    main()
