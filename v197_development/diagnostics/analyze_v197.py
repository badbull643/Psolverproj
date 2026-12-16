"""Post-primary descriptive economics, never used in solver."""
import json,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
rows=json.load(open(R/'summary_v197.json'))['rows']
arms=('supplied','empty','learned')
parts=('all','exposed','fit','validation','exposed_not_fit','fresh')
def select(r,p):
    return p=='all' or p=='exposed' and r['partition']!='fresh' or r['partition']==p
def aggregate(rs):
    return dict(total=len(rs),correct=sum(r['correct'] for r in rs),verified=sum(r['verified'] for r in rs),errors=sum(bool(r['error']) or r['exit']!=0 or r['watchdog'] or r['verified'] and not r['correct'] for r in rs),paid=sum(r['paid'] for r in rs),cpu=sum(r['cpu'] for r in rs),learned_correct=sum(bool(r['learned_hits']) and r['correct'] for r in rs),native_fibre=sum(r['child']=='proof/fibre-evaluate' and r['correct'] for r in rs))
out={p:{m:aggregate([r for r in rows if select(r,p) and r['mode']==m]) for m in arms} for p in parts}
for p in parts:
    print(p,out[p])
by=collections.defaultdict(dict)
for r in rows:by[(r['cohort'],r['id'])][r['mode']]=r
def describe(a,b,p):
    z=[v for v in by.values() if select(v[a],p)]
    common=[v for v in z if v[a]['correct'] and v[b]['correct']]
    gains=[(v[a]['cohort'],v[a]['id'],v[a]['paid'],v[b]['paid'],v[a]['answer']) for v in z if v[a]['correct'] and not v[b]['correct']]
    losses=[(v[a]['cohort'],v[a]['id'],v[a]['paid'],v[b]['paid'],v[b]['answer']) for v in z if v[b]['correct'] and not v[a]['correct']]
    return dict(common=len(common),common_paid_a=sum(v[a]['paid'] for v in common),common_paid_b=sum(v[b]['paid'] for v in common),common_cpu_a=sum(v[a]['cpu'] for v in common),common_cpu_b=sum(v[b]['cpu'] for v in common),gains=gains,losses=losses)
comparison={p:{a+'_vs_'+b:describe(a,b,p) for a,b in [('learned','empty'),('learned','supplied'),('supplied','empty')]} for p in parts}
print('comparisons',json.dumps(comparison,indent=2))
for k,v in by.items():
    if k[0]=='v197_fresh' or k==('v188_breadth','16'): print('case',k,[(m,v[m]['correct'],v[m]['answer'],v[m]['paid'],v[m]['child'],v[m]['learned_hits']) for m in arms])
bad=[]
for r in rows:
    p=R/'results_v197'/r['cohort']/r['mode']/r['id']/'answer.json'
    if not p.exists():bad.append((str(p),'missing'));continue
    a=json.load(open(p))
    if sum(a.get('work',{}).values())!=a.get('total_paid'):bad.append((str(p),'ledger'))
print('ledger_errors',bad)
t=json.load(open(R/'training_report.json'))
assert sum(t['work'].values())==t['construction_and_validation_paid']
result=dict(aggregates=out,comparisons=comparison,ledger_errors=bad,training_paid=t['total_paid'],fresh=[{m:v[m] for m in arms} for k,v in by.items() if k[0]=='v197_fresh'],v188_target=by[('v188_breadth','16')])
(R/'diagnostics/economics_v197.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
