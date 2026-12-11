#!/usr/bin/env python3
"""V2 recovery amendment: count only the explicit token-repeat abort as an
unsuccessful scheduled attempt. Keep the original log and locked files intact.
All other HTTP/network errors stop without consuming an attempt.
Place alongside feedback_v2.py; Python standard library only.
"""
import collections
import hashlib
import json
import sys
import time
import urllib.error
from math import comb
from pathlib import Path
import feedback_v2 as v2

ROOT = v2.ROOT
ORIGINAL = ROOT / 'v2_generations.jsonl'
RECOVERED = ROOT / 'v2_recovered_generations.jsonl'
MANIFEST = ROOT / 'v2_recovery_manifest.json'
SUMMARY = ROOT / 'v2_recovered_summary.json'
ERROR = 'prediction aborted, token repeat limit reached'
FEEDBACK = 'The inference server aborted due to repeated output; no complete candidate was returned. Produce a fresh complete JSON proposal.'
POLICY = 'v2-recovery-1: exact repeat-limit HTTP 500 consumes one unsuccessful scheduled attempt; no automatic retry, no sampler changes; other failures stop. Partial output unavailable.'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_abort(row):
    require(row.get('status') == 'repeat_abort', 'Unexpected abort status')
    require(row['response'] == {'error': ERROR}, 'Unexpected abort body')
    require(row.get('http_status') == 500, 'Unexpected abort HTTP status')
    require(row['ok'] is False and row['feedback'] == FEEDBACK and row['constructive'] == FEEDBACK, 'Invalid abort scoring or feedback')
    require(row.get('verify_ns') == 0, 'Abort has no verifier time')


def replay(p, prot, complete=False):
    rows = [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines()]
    meta = rows[0]['metadata']
    require(meta['protocol_sha256'] == v2.sha(ROOT / 'protocol.json') and meta['runner_sha256'] == v2.sha(Path(v2.__file__)) and meta['model']['digest'] == v2.DIGEST and meta['settings'] == v2.SETTINGS, 'Log does not match locked experiment')
    tasks = {c['id']: c for c in prot['tasks']}
    hist = collections.defaultdict(list)
    i = 1
    for spec in prot['schedule']:
        key = spec['task'], spec['arm']
        prior = hist[key]
        if any(r['ok'] for r in prior):
            continue
        if i == len(rows):
            require(not complete, 'Run incomplete')
            break
        row = rows[i]
        require(all(row[k] == value for k, value in spec.items()), f'Schedule mismatch at row {i}')
        require(row['prompt'] == v2.prompt_for(tasks[spec['task']], spec['arm'], prior), f'Prompt mismatch at row {i}')
        if row.get('status') == 'repeat_abort':
            validate_abort(row)
        else:
            require('status' not in row, 'Unknown status')
            require(row['response'].get('done') is True and isinstance(row['response'].get('response'), str), 'Incomplete normal response')
            require((row['ok'], row['feedback'], row['constructive']) == v2.evaluate(tasks[spec['task']], row['response']['response']), f'Checker mismatch at row {i}')
        require(type(row['wall_ns']) is int and row['wall_ns'] >= 0, 'Invalid wall time')
        hist[key].append(row)
        i += 1
    require(i == len(rows), 'Unexpected extra log rows')
    return hist, meta


def prepare(prot):
    # Preserve original exact bytes; reject ambiguous or externally changed logs.
    original = ORIGINAL.read_bytes()
    require(original.endswith(b'\n'), 'Original log has incomplete last line; stop for manual recovery')
    v2.read_log(ORIGINAL, prot)
    manifest = {'policy': POLICY, 'original_sha256': digest(original), 'original_bytes': len(original), 'original_rows': len(original.splitlines()) - 1, 'protocol_sha256': v2.sha(ROOT / 'protocol.json'), 'recovery_launcher_sha256': digest(Path(__file__).read_bytes()), 'historical_unlogged_failed_requests': 'At least one before amendment; actual total unknown. Not included in recorded timing.'}
    if MANIFEST.exists():
        require(json.loads(MANIFEST.read_text(encoding='utf-8')) == manifest, 'Recovery manifest mismatch: original log or recovery policy changed')
    else:
        require(not RECOVERED.exists(), 'Recovered log exists without manifest; stop for inspection')
        with MANIFEST.open('x', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2)
    if not RECOVERED.exists():
        with RECOVERED.open('xb') as f:
            f.write(original)
    require(RECOVERED.read_bytes().startswith(original), 'Recovered log does not preserve the original prefix')
    return replay(RECOVERED, prot)


def attempt(spec, c, prior):
    prompt = v2.prompt_for(c, spec['arm'], prior)
    body = dict(model=v2.MODEL, prompt=prompt, stream=False, format='json', options=dict(v2.SETTINGS, seed=spec['seed']))
    start = time.perf_counter_ns()
    try:
        resp = v2.request('/api/generate', body)
    except urllib.error.HTTPError as exc:
        wall = time.perf_counter_ns() - start
        raw = exc.read().decode('utf-8', errors='replace')
        try:
            err = json.loads(raw)
        except ValueError:
            err = None
        if exc.code == 500 and err == {'error': ERROR}:
            return dict(spec, prompt=prompt, response=err, status='repeat_abort', http_status=500, ok=False, feedback=FEEDBACK, constructive=FEEDBACK, wall_ns=wall, verify_ns=0)
        raise RuntimeError(f'Other HTTP failure {exc.code}: {raw}. No attempt recorded.') from exc
    wall = time.perf_counter_ns() - start
    require(resp.get('done') is True and isinstance(resp.get('response'), str), 'Incomplete response; no attempt recorded')
    start = time.perf_counter_ns()
    ok, feedback, constructive = v2.evaluate(c, resp['response'])
    return dict(spec, prompt=prompt, response=resp, ok=ok, feedback=feedback, constructive=constructive, wall_ns=wall, verify_ns=time.perf_counter_ns()-start)


def summarise(prot):
    hist, _ = replay(RECOVERED, prot, complete=True)
    out = {'recovery_policy': POLICY, 'cost_warning': 'Token counts are lower bounds: aborted responses expose no token counts. Historical failed requests before the amendment are not logged. Wall times include recorded aborts only.'}
    for arm in v2.ARMS:
        groups = [hist[c['id'], arm] for c in prot['tasks']]
        rows = [r for group in groups for r in group]
        good = {c['id']: any(r['ok'] for r in group) for c, group in zip(prot['tasks'], groups)}
        uncertain = {c['id']: not good[c['id']] and any(r.get('status') == 'repeat_abort' for r in group) for c, group in zip(prot['tasks'], groups)}
        complete_rows = [r for r in rows if r.get('status') != 'repeat_abort']
        out[arm] = dict(solved=sum(good.values()), tasks=len(groups), calls=len(rows), repeat_aborts=len(rows)-len(complete_rows), completed_responses=len(complete_rows), prompt_tokens=sum(r['response'].get('prompt_eval_count', 0) for r in complete_rows), output_tokens=sum(r['response'].get('eval_count', 0) for r in complete_rows), wall_ns=sum(r['wall_ns'] for r in rows), verify_ns=sum(r['verify_ns'] for r in rows), load_ns_known=sum(r['response'].get('load_duration', 0) for r in complete_rows), task_success=good, unresolved_without_abort=uncertain, hypothetical_success_bounds=[sum(good.values()), sum(good.values())+sum(uncertain.values())])
    a, b = out['D']['task_success'], out['F']['task_success']
    wins = sum(a[k] and not b[k] for k in a)
    losses = sum(b[k] and not a[k] for k in a)
    n = wins + losses
    out['primary_D_vs_F_operational'] = dict(wins=wins, losses=losses, ties=len(a)-n, exact_two_sided_p=min(1, 2*sum(comb(n,k) for k in range(min(wins,losses)+1))/2**n) if n else 1, note='Aborts count as operational non-success; recovery amendment is post hoc.')
    out['D_minus_F_hypothetical_solved_count_bounds'] = [out['D']['hypothetical_success_bounds'][0]-out['F']['hypothetical_success_bounds'][1], out['D']['hypothetical_success_bounds'][1]-out['F']['hypothetical_success_bounds'][0]]
    SUMMARY.write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(json.dumps(out, indent=2))


def run():
    require(not sys.flags.optimize, 'Run without Python -O; original replay uses assertions')
    prot = v2.protocol()
    meta = v2.preflight()
    hist, old = prepare(prot)
    require(old['model']['digest'] == meta['model']['digest'] and old['version'] == meta['version'], 'Model/runtime changed; stop')
    tasks = {c['id']: c for c in prot['tasks']}
    print('Recovery: original log preserved; continuing in', RECOVERED.name, flush=True)
    for spec in prot['schedule']:
        prior = hist[spec['task'], spec['arm']]
        if any(r['ok'] for r in prior) or len(prior) >= spec['round']:
            continue
        row = attempt(spec, tasks[spec['task']], prior)
        v2.append(RECOVERED, row)
        prior.append(row)
        label = 'REPEAT-ABORT (recorded)' if row.get('status') == 'repeat_abort' else ('PASS' if row['ok'] else 'fail')
        print(spec['task'], spec['arm'], spec['round'], label, flush=True)
    summarise(prot)


if __name__ == '__main__':
    try:
        run()
    except (OSError, ValueError, RuntimeError, AssertionError, KeyError) as exc:
        print('Stopped safely:', exc, '\nKeep all log files. Run this same recovery launcher again to resume.', file=sys.stderr)
        sys.exit(1)
