"""Follow the strongest transferable signal at the first grade change per order."""
from difflib import SequenceMatcher
from pathlib import Path
import sys
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from CP102.run import experiment, cases, write, ORDERS101
from CP102.diagnose import contrast
from CP102.intervene import transplant, measure, clone
from psolver import engine,lab


def strongest(report):
    def priority(k):
        evidence = list(report['outcomes'].values())
        paired = sum(k in item['paired'] for item in evidence)
        partial = sum(k in item['forward_only'] or k in item['reverse_only'] for item in evidence)
        return paired,partial
    return max(sorted(report['components']),key=priority)


def edits(left,right):
    diff = SequenceMatcher(None,left.successes,right.successes,autojunk=False)
    for op,i,j,k,l in diff.get_opcodes():
        if op=='equal':
            continue
        spans = [(i,j,k,l)]
        # Also separate adjacent edits when the tasks align exactly.
        if j-i==l-k and j-i>1 and all(
            left.successes[i+t][0] is right.successes[k+t][0] for t in range(j-i)):
            spans.extend((i+t,i+t+1,k+t,k+t+1) for t in range(j-i))
        for u,v,x,y in spans:
            a,b = clone(left),clone(right)
            a.successes[u:v] = right.successes[x:y]
            b.successes[x:y] = left.successes[u:v]
            for w in (a,b):
                w.numbers.library = engine.acquire(w.a,w.successes)
            yield f'{op}_{u}_{v}_{x}_{y}',a,b


def split(name,left,right):
    if name=='acquisition':
        yield from edits(left,right)
    elif name=='evaluator':
        for label,fields in [('expression',('best','polarity')),
                             ('experience',('examples','count','rng','proposals'))]:
            a,b = clone(left),clone(right)
            x,y = a.learning.search,b.learning.search
            for f in fields:
                v = getattr(x,f)
                setattr(x,f,getattr(y,f))
                setattr(y,f,v)
            yield label,a,b
    else:
        sets = {
            'routing':dict(published=('learning.latest',),
                           deployment=('learning.champions','learning.matches','learning.pending',
                                       'learning.predictions'),
                           schedule=('learning.last','learning.log','learning.routes')),
            'method':dict(expression=('numbers.method',),receipt=('numbers.reflection',))}
        for label,paths in sets.get(name,{}).items():
            yield label,transplant(left,right,paths),transplant(right,left,paths)


def study(name,left,right,blocks):
    prior = json.loads((HERE/(name+'.json')).read_text())
    group = strongest(contrast(prior))
    result = dict(parent=group,parts={})
    if group=='acquisition':
        for label,w in [('live',left),('alternative',right)]:
            result[label]=[lab.raw(p) for _,p in w.successes]
            result[label+'_rules']=[lab.raw(r.args[0]) for r in w.numbers.library.args]
    if group=='evaluator':
        for label,w in [('live',left),('alternative',right)]:
            search = w.learning.search
            result[label] = dict(program=lab.raw(search.best),polarity=search.polarity,
                                 count=search.count)
    for arm,w in [('base',left),('alt',right)]:
        if measure(clone(w),blocks)['events']!=prior[arm]['events']:
            raise ValueError('endpoint changed')
    for label,a,b in split(group,left,right):
        print(name,group,label,flush=True)
        if group=='acquisition':
            result.setdefault('rebuilt',{})[label]=[
                [lab.raw(r.args[0]) for r in w.numbers.library.args] for w in (a,b)]
        pair = dict(forward=measure(a,blocks),reverse=measure(b,blocks))
        report = contrast(dict(prior,swaps={label:pair}))
        result['parts'][label] = dict(measures=pair,effects=report['components'][label],
              paired=[k for k,v in report['outcomes'].items() if v['paired']])
    write('detail_'+name,result)


if __name__=='__main__':
    for spec in sys.argv[1:] or ORDERS101:
        order,_,step = spec.partition('_')
        if order not in ORDERS101:
            raise ValueError(order)
        experiment(order,int(step) if step else cases(order)[0]['step'],study)
