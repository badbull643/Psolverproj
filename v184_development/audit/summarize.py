"""Post-primary reporting only. Paired cohorts and explicit training expenditure."""
import collections,csv,json,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text())
def write(p,v):(ROOT/p).write_text(json.dumps(v,indent=1)+'\n')
s=read('summary.json');rows=s['rows'];groups=collections.defaultdict(dict)
for r in rows:groups[r['cohort'],r['mode']][r['id']]=r
cohorts=['regression','fresh'];modes=list(dict.fromkeys(r['mode'] for r in rows))
pairs=[('v184-open','v183-debt'),('v184-obligation','v183-debt'),('v184-open-transfer','v184-open'),('v184-obligation-transfer','v184-obligation'),('v184-obligation','v184-open'),('v184-obligation-transfer','v184-open-transfer')]
comparisons={}
for cohort in cohorts:
    for a,b in pairs:
        x=groups[cohort,a];y=groups[cohort,b];f=lambda z:z['status']=='certified_cut'
        common=[i for i in x if f(x[i]) and f(y[i])]
        gain=[i for i in x if f(x[i]) and not f(y[i])]
        loss=[i for i in x if f(y[i]) and not f(x[i])]
        comparisons['/'.join((cohort,a,b))]=dict(common=common,gained=gain,lost=loss,common_a_paid=sum(x[i]['paid'] for i in common),common_b_paid=sum(y[i]['paid'] for i in common))
cat=read('knowledge.json')['entries'];tr=read('training/summary.json')
training=dict(tasks=len(tr['records']),solved=sum(r['status']=='certified_cut' for r in tr['records']),definitions=len(cat),dependent_definitions=sum('"call"' in json.dumps(r['body']) for r in cat),total_paid=tr['total_paid'],solve_paid=sum(r['solve_paid'] for r in tr['records']),promotion_paid=sum(r['promotion_paid'] for r in tr['records']))
extras={}
for cohort in cohorts:
    for mode in modes:
        rs=list(groups[cohort,mode].values());solved=[r for r in rs if r['status']=='certified_cut']
        extras[cohort+'/'+mode]=dict(unresolved=sum(r['status']=='unresolved' for r in rs),positive_total=sum(r['phase']!='negative' for r in rs),negative_total=sum(r['phase']=='negative' for r in rs),solved_max_primitive_cost=max((r['primitive_cost'] for r in solved),default=None),median_solved_paid=statistics.median(r['paid'] for r in solved) if solved else None,named_ids=[r['id'] for r in solved if r.get('used_definitions',0)],reasons=dict(collections.Counter(r.get('reason','process failure') for r in rs)))
out=dict(training=training,aggregates=s['aggregates'],paired=comparisons,extras=extras,posthoc=read('posthoc_extended_grid.json')['totals'])
write('aggregates.json',out)
fields=list(dict.fromkeys(k for r in rows for k in r))
with (ROOT/'outcomes.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
for mode in modes:
    vals=[s['aggregates'][cohort+'/'+mode] for cohort in cohorts]
    print(mode,'cuts',[v['cuts'] for v in vals],'obstructions',[v['obstructions'] for v in vals],'named',[v['named_successes'] for v in vals],'paid',[v['paid'] for v in vals],'grid',[out['posthoc'].get(c+'/'+mode,{}).get('passing',0) for c in cohorts])
print('paired',json.dumps(comparisons));print('training',training)
