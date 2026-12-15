"""Score finished runs against answer files (run after the runs, never during). Usage: python score.py RESULTS PROBLEMS_DIR"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_run import normal
res, probs = sys.argv[1], sys.argv[2]
rows = []
for pid in sorted(os.listdir(res)):
    af = os.path.join(probs, pid, 'answer.json')
    if not os.path.isdir(os.path.join(res, pid)) or not os.path.exists(af): continue
    truth = normal(str(json.load(open(af, encoding='utf-8'))['answer']))
    r = {}
    for arm in 'AB':
        f = os.path.join(res, pid, 'arm_' + arm, 'final.json')
        if os.path.exists(f): r[arm] = json.load(open(f, encoding='utf-8'))['final_answer'] == truth
    rows.append((pid, r)); print(pid, ' '.join(f'{k}:{"RIGHT" if v else "wrong"}' for k, v in sorted(r.items())))
for arm in 'AB':
    done = [r[arm] for _, r in rows if arm in r]
    if done: print(f'arm {arm}: {sum(done)}/{len(done)} correct')
both = [(r['A'], r['B']) for _, r in rows if 'A' in r and 'B' in r]
if both: print(f'paired: B right & A wrong {sum(1 for a, b in both if b and not a)}, A right & B wrong {sum(1 for a, b in both if a and not b)}')
