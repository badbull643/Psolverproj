"""Run one problem through one arm with the local Qwen model (standard library only).

    python qwen_run.py PROBLEM_FOLDER --arm A      Qwen alone
    python qwen_run.py PROBLEM_FOLDER --arm B      Qwen + solver
    python qwen_run.py PROBLEM_FOLDER --arm B --dry-run   plumbing test without Ollama (canned replies)

PROBLEM_FOLDER holds statement.md. This program never reads answer files. Everything it sends and receives is
written to RESULTS/<problem>/<arm>/ unchanged. Settings come from config.json; nothing is chosen per problem.
Autonomy (charter §2): start it and leave it; do not change anything while it runs.
"""
import argparse, collections, hashlib, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'solver'))

def load_config():
    path = os.path.join(HERE, 'config.json'); raw = open(path, 'rb').read()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()

# ---------------------------------------------------------------- Ollama
class Ollama:
    def __init__(self, cfg, dry=False):
        self.url = cfg['ollama_url'].rstrip('/'); self.model = cfg['model']; self.opts = cfg['options']; self.dry = dry
        self.tokens = 0; self.calls = 0
    def check_model(self, expected):
        if self.dry: return 'dry-run'
        with urllib.request.urlopen(self.url + '/api/tags', timeout=30) as r: tags = json.load(r)
        for m in tags.get('models', []):
            if m.get('name') == self.model or m.get('model') == self.model:
                d = m.get('digest', '')
                if not d.startswith(expected): raise SystemExit(f'model digest {d[:12]} does not match the frozen {expected}')
                return d
        raise SystemExit(f'model {self.model} not found in Ollama')
    def chat(self, messages, seed, timeout):
        self.calls += 1
        if self.dry: return self._dry(messages), 0
        body = dict(model=self.model, messages=messages, stream=False, options=dict(self.opts, seed=seed))
        req = urllib.request.Request(self.url + '/api/chat', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=max(5, timeout)) as r: out = json.load(r)
        n = out.get('eval_count', 0) + out.get('prompt_eval_count', 0); self.tokens += n
        return out['message']['content'], n
    def _dry(self, messages):
        last = messages[-1]['content']
        if 'Translate' in messages[0]['content'] and os.environ.get('DRY_ENCODING'):
            return '```python\n' + open(os.environ['DRY_ENCODING'], encoding='utf-8').read() + '\n```'
        return 'Dry run.\nFINAL ANSWER: 1'

# ---------------------------------------------------------------- answers
def _boxed(text):
    out = []; i = 0
    while True:
        i = text.find('\\boxed{', i)
        if i < 0: return out
        j = i + 7; depth = 1
        while j < len(text) and depth:
            depth += {'{': 1, '}': -1}.get(text[j], 0); j += 1
        out.append(text[i + 7:j - 1]); i = j

def extract(text):
    """The answer Qwen states: a 'FINAL ANSWER:' line if there is one, otherwise the last \\boxed{...}."""
    m = re.findall(r'FINAL ANSWER\**\s*[:：]\s*\**\s*(.+)', text, flags=re.I)
    if m:
        a = m[-1]
        b = _boxed(a)
        a = b[-1] if b else a
    else:
        b = _boxed(text)
        if not b: return None
        a = b[-1]
    a = a.strip().strip('.').strip().replace('$', '').replace('\\(', '').replace('\\)', '').replace('\\[', '').replace('\\]', '').strip()
    return a or None

def normal(a):
    if a is None: return None
    s = a.strip().lower().replace(' ', '')
    if s in ('yes', 'true'): return 'True'
    if s in ('no', 'false'): return 'False'
    nums = re.findall(r'-?\d+(?:/\d+)?', s)
    if s.startswith('[') or s.startswith('{') or (',' in s and len(nums) > 1):
        return str(sorted(int(x) for x in nums if '/' not in x))
    s = s.replace(',', '')
    if re.fullmatch(r'-?\d+', s): return str(int(s))
    return s

def vote(answers):
    c = collections.Counter(a for a in answers if a is not None)
    return c.most_common(1)[0][0] if c else None

SOLVE_SYS = ('You are solving a competition mathematics problem. Work it out carefully, then give the final answer on its own '
             'line in the form "FINAL ANSWER: <answer>". For a list, give the numbers in square brackets; for yes/no questions answer yes or no.')

# ---------------------------------------------------------------- arms
def arm_A(q, cfg, statement, budget, log):
    t0 = time.time(); answers = []; i = 0
    while time.time() - t0 < budget and i < cfg['arm_A']['max_samples']:
        left = budget - (time.time() - t0)
        try: txt, n = q.chat([{'role': 'system', 'content': SOLVE_SYS}, {'role': 'user', 'content': statement}], cfg['seed'] + i, left)
        except Exception as e:
            log.append(dict(step='solve', sample=i, error=repr(e))); break
        a = normal(extract(txt)); answers.append(a)
        log.append(dict(step='solve', sample=i, seconds=round(time.time() - t0, 1), tokens=n, reply=txt, answer=a)); i += 1
    return vote(answers), answers

def smoke_test(Spec, p):
    """Load the encoding and run its condition on a few small objects. Returns an error message, or None."""
    import itertools as it, signal
    try:
        sp = Spec(p); errs = sp.problems()
        if errs: return '; '.join(errs)
        if sp.outside: return None
        small = {k: (min(v, 4) if isinstance(v, int) and not isinstance(v, bool) else v) for k, v in sp.params.items()}
        if sp.kind == 'value': return None
        S = sp.space(small); t0 = time.time()
        for x in it.islice(iter(S), 30):
            sp.holds(x, small)
            if sp.kind in ('max', 'min') and sp.score is not None: sp.val(x, small)
            if time.time() - t0 > 5: break
        return None
    except Exception as e:
        return repr(e)[:400]

def arm_B(q, cfg, statement, budget, log, workdir, library):
    from psolve.spec import Spec
    t0 = time.time(); left = lambda: budget - (time.time() - t0)
    guide = open(os.path.join(HERE, 'FORMAT_GUIDE.md'), encoding='utf-8').read()
    examples = ''.join(f'\nExample problem:\n{open(os.path.join(HERE, "examples", e + ".md"), encoding="utf-8").read()}\nExample encoding:\n```python\n'
                       f'{open(os.path.join(HERE, "examples", e + ".py"), encoding="utf-8").read()}```\n' for e in cfg['arm_B']['examples'])
    msgs = [{'role': 'system', 'content': guide + examples}, {'role': 'user', 'content': 'Problem:\n' + statement}]
    enc_path = None
    for attempt in range(cfg['arm_B']['encode_tries']):
        if left() < 30: break
        try: txt, n = q.chat(msgs, cfg['seed'] + 100 + attempt, left())
        except Exception as e: log.append(dict(step='encode', attempt=attempt, error=repr(e))); break
        code = re.findall(r'```(?:python)?\n(.*?)```', txt, flags=re.S)
        code = code[0] if code else txt
        p = os.path.join(workdir, f'encoding_{attempt}.py'); open(p, 'w', encoding='utf-8').write(code)
        problem = smoke_test(Spec, p)
        log.append(dict(step='encode', attempt=attempt, tokens=n, reply=txt, file=os.path.basename(p), problem=problem))
        if problem is None: enc_path = p; break
        msgs += [{'role': 'assistant', 'content': txt}, {'role': 'user', 'content': f'The encoding failed to load: {problem}\nFix it and reply with the corrected encoding only.'}]
    evidence = 'The solver could not run: no valid encoding was produced.'
    solver_runs = 0
    while enc_path and solver_runs < cfg['arm_B'].get('solver_runs', 2):
        solver_runs += 1
        import subprocess
        sb = max(10, left() * cfg['arm_B']['solver_share']); out = os.path.join(workdir, 'solver.json')
        cmd = [sys.executable, '-m', 'psolve.run', enc_path, '--budget', str(int(sb)), '--library', library, '--out', out]
        try: subprocess.run(cmd, cwd=os.path.join(HERE, '..', 'solver'), timeout=sb + 60, capture_output=True)
        except subprocess.TimeoutExpired: pass
        if os.path.exists(out):
            rec = json.load(open(out, encoding='utf-8')); evidence = open(os.path.splitext(out)[0] + '.txt', encoding='utf-8').read()
            log.append(dict(step='solver', seconds=rec.get('seconds'), answer=rec.get('answer'), strength=rec.get('strength')))
        else:
            evidence = 'The solver was stopped by its watchdog before reporting.'
            log.append(dict(step='solver', killed=True))
        failed = 'failed with an error' in evidence and 'ANSWER: none found' in evidence
        if not failed or left() < 120 or solver_runs >= cfg['arm_B'].get('solver_runs', 2): break
        err = next((l for l in evidence.splitlines() if 'failed with an error' in l), '')
        msgs += [{'role': 'user', 'content': f'Running the encoding gave an error: {err}\nFix the encoding and reply with the corrected encoding only.'}]
        try: txt, n = q.chat(msgs, cfg['seed'] + 150 + solver_runs, left())
        except Exception as e: log.append(dict(step='repair', error=repr(e))); break
        code = re.findall(r'```(?:python)?\n(.*?)```', txt, flags=re.S); code = code[0] if code else txt
        p = os.path.join(workdir, f'encoding_repair_{solver_runs}.py'); open(p, 'w', encoding='utf-8').write(code)
        problem = smoke_test(Spec, p)
        log.append(dict(step='repair', tokens=n, reply=txt, file=os.path.basename(p), problem=problem))
        msgs += [{'role': 'assistant', 'content': txt}]
        if problem is not None: break
        enc_path = p
    open(os.path.join(workdir, 'evidence.txt'), 'w', encoding='utf-8').write(evidence + '\n')
    prompt = (f'Problem:\n{statement}\n\nA computer solver worked on this problem from an encoding of it. Its evidence report follows. '
              f'The report can be wrong if the encoding misread the problem, so check it against the problem.\n\n{evidence}')
    answers = []; i = 0
    while left() > 5 and i < cfg['arm_B']['answer_samples']:
        try: txt, n = q.chat([{'role': 'system', 'content': SOLVE_SYS}, {'role': 'user', 'content': prompt}], cfg['seed'] + 200 + i, left())
        except Exception as e: log.append(dict(step='answer', sample=i, error=repr(e))); break
        a = normal(extract(txt)); answers.append(a)
        log.append(dict(step='answer', sample=i, tokens=n, reply=txt, answer=a)); i += 1
    return vote(answers), answers

def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(); ap.add_argument('problem'); ap.add_argument('--arm', choices='AB', required=True)
    ap.add_argument('--results', default=os.path.join(HERE, '..', 'results')); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    cfg, cfg_hash = load_config()
    pid = os.path.basename(os.path.normpath(a.problem))
    statement = open(os.path.join(a.problem, 'statement.md'), encoding='utf-8').read().strip()
    out = os.path.join(a.results, pid, 'arm_' + a.arm); os.makedirs(out, exist_ok=True)
    q = Ollama(cfg, a.dry_run); digest = q.check_model(cfg['model_digest_prefix'])
    log = []; t0 = time.time()
    if a.arm == 'A': final, all_answers = arm_A(q, cfg, statement, cfg['budget_seconds'], log)
    else: final, all_answers = arm_B(q, cfg, statement, cfg['budget_seconds'], log, out, os.path.join(a.results, 'library_B.json'))
    res = dict(problem=pid, arm=a.arm, final_answer=final, sample_answers=all_answers, seconds=round(time.time() - t0, 1),
               tokens=q.tokens, calls=q.calls, model=cfg['model'], model_digest=digest, config_sha256=cfg_hash,
               dry_run=a.dry_run, started=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t0)))
    json.dump(log, open(os.path.join(out, 'transcript.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(res, open(os.path.join(out, 'final.json'), 'w', encoding='utf-8'), indent=1)
    print(f'{pid} arm {a.arm}: FINAL ANSWER {final}  ({res["seconds"]} s, {q.tokens} tokens)')

if __name__ == '__main__':
    main()
