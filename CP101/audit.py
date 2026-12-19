"""Grade longitudinal effects independently of the consequence program search."""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP101.discover import load, external, sign, ORDERS101, write


def summarize(rows):
    counts = Counter()
    for r in rows:
        counts['pairs'] += 1
        seen = external(r)
        counts['grades'] += int(bool(seen['grade_changes']))
        counts['integer_net'] += int('integer' in seen['correct_delta'])
        counts['integer_more'] += int(seen['correct_delta'].get('integer',0)>0)
        counts['integer_less'] += int(seen['correct_delta'].get('integer',0)<0)
        counts['cross_integer'] += int('integer' in seen['correct_delta'] and r['kind']!='integer')
        counts['panels'] += int('panel_labels' in seen['correct_delta'])
        if 'later' in r:
            fields = list(r['later'])
            counts['changed'] += int(bool(fields))
            counts['cross'] += int(any(k.split('.')[0]!=r['kind'] for k in fields))
            counts['learning_counts'] += int(any(k.endswith(('.bank.revisions','.bank.policy_changes'))
                                                 for k in fields))
            counts['cross_learning'] += int(any(k.endswith(('.bank.revisions','.bank.policy_changes'))
                                                and k.split('.')[0]!=r['kind'] for k in fields))
        else:
            counts['events'] += int(r['base_events']!=r['alt_events'])
            counts['work'] += int(any(r['base_kinds'][k].get(field,0)!=r['alt_kinds'][k].get(field,0)
                                      for k in r['base_kinds'] for field in
                                      ('tests','work','expansions','reflection_work','cells','cell_reads')))
    return counts


def baselines(test,forecasts):
    totals = Counter()
    per_case = []
    for i,r in enumerate(test):
        counts = Counter()
        for k,column in forecasts.items():
            y = sign(r['later'].get(k,0))
            previous = sign(r['early'].get(k,0))
            counts['targets'] += 1
            counts['changed'] += int(y!=0)
            counts['unchanged_correct'] += int(y==0)
            counts['repeat_correct'] += int(y==previous)
            counts['model_correct'] += int(y==column[i])
            counts['model_direction'] += int(y!=0 and y==column[i])
            counts['repeat_direction'] += int(y!=0 and y==previous)
        totals.update(counts)
        per_case.append(dict(step=r['step'],scores=counts))
    return dict(totals=totals,cases=per_case)


def main():
    live,control = [],[]
    for order in ORDERS101:
        records,paired = load(order),load('memory_'+order)
        for r,p in zip(records,paired,strict=True):
            if any(r[k]!=p[k] for k in ('step','block','kind','early')):
                raise ValueError('different interventions')
        live.extend(records)
        control.extend(paired)
    report = dict(live=summarize(live),memory=summarize(control),
                  predictions=baselines(load('remix'),json.loads((HERE/'forecasts.json').read_text())))
    write('audit',report)
    print(report['live'],report['memory'],report['predictions']['totals'])


if __name__=='__main__':
    main()
