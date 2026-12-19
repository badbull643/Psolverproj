"""Infer effects from interventions, without using component names as evidence."""
from collections import Counter,defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP102.run import cases, write, ORDERS101


def grades(outcome):
    result = {kind+'/'+str(i):v for kind,items in outcome['grades'].items()
              for i,v in enumerate(items,1)}
    result['panel_labels'] = outcome['panel']
    return result


def direction(left,right):
    if isinstance(left,int):
        return right-left
    success = {'ok','proved','verified','compared'}
    return int(right in success)-int(left in success)


def contrast(case):
    left,right = grades(case['base']),grades(case['alt'])
    if left.keys()!=right.keys():
        raise ValueError('different workloads')
    targets = {k for k in left if left[k]!=right[k]}
    evidence = {k:dict(before=left[k],after=right[k],delta=direction(left[k],right[k]),
                       paired=[],forward_only=[],reverse_only=[]) for k in sorted(targets)}
    summary = {}
    for name,trial in case['swaps'].items():
        f,r = grades(trial['forward']),grades(trial['reverse'])
        if left.keys()!=f.keys() or left.keys()!=r.keys():
            raise ValueError('unpaired measurement')
        for k,row in evidence.items():
            add,remove = f[k]==right[k],r[k]==left[k]
            if add or remove:
                row['paired' if add and remove else 'forward_only' if add else 'reverse_only'].append(name)
        # Effects on outcomes that agreed at both endpoints expose side effects.
        side = sorted(k for k in left.keys()-targets if f[k]!=left[k] or r[k]!=right[k])
        summary[name] = dict(forward_match=f==right,reverse_match=r==left,side_effects=side,
                             forward_effects={k:f[k] for k in sorted(left) if f[k]!=left[k]},
                             reverse_effects={k:r[k] for k in sorted(left) if r[k]!=right[k]})
    return dict(kind=case['kind'],step=case['step'],outcomes=evidence,components=summary)


def summarize(reports):
    totals = Counter()
    components = defaultdict(Counter)
    for name,report in reports.items():
        totals['cases'] += 1
        full = False
        for k,s in report['components'].items():
            c = components[k]
            c['tested'] += 1
            c['side_effects'] += bool(s['side_effects'])
            c['forward_effect'] += bool(s['forward_effects'])
            c['reverse_effect'] += bool(s['reverse_effects'])
            if s['forward_match'] and s['reverse_match']:
                c['complete'] += 1
                full = True
        totals['complete'] += full
        totals['any_paired'] += any(row['paired'] for row in report['outcomes'].values())
        for task,row in report['outcomes'].items():
            label = task.split('/')[0]
            totals[label+'_changes'] += 1
            totals[label+'_paired'] += bool(row['paired'])
            if row['delta']:
                change = 'gain' if row['delta']>0 else 'loss'
                totals[label+'_'+change] += 1
                totals[label+'_paired_'+change] += bool(row['paired'])
            for k in row['paired']:
                components[k][label+'_paired'] += 1
    return dict(totals=totals,components=dict(components),reports=reports)


def load():
    reports = {}
    for order in ORDERS101:
        for r in cases(order):
            name = order+'_'+str(r['step'])
            case = json.loads((HERE/(name+'.json')).read_text())
            if (case['base']['grades']!=r['base'] or case['alt']['grades']!=r['alt']
                or case['alt']['events']!=r['shadow_events']):
                raise ValueError(name)
            reports[name] = contrast(case)
    return summarize(reports)


if __name__=='__main__':
    data = load()
    write('effects',data)
    print(data['totals'])
    for name,row in data['components'].items():
        print(name,row)
