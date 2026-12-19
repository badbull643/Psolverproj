"""Paired state replacement experiments on idle, related PSolver workspaces."""
from copy import copy
from CP101.branches import clone
from CP101.run import check_inputs, run
from CP99.router import fork


# These are coherence boundaries, not a mapping from state to outcomes.
GROUPS = {
    'finite': ('session',),
    'acquisition': ('successes','numbers.library'),
    'votes': ('votes',),
    'method': ('numbers.method','numbers.reflection'),
    'sequences': ('series',),
    'proofs': ('proofs',),
    'local': ('learning.local',),
    'routing': ('learning.latest','learning.champions','learning.matches',
                'learning.pending','learning.predictions','learning.last',
                'learning.log','learning.routes'),
    'evaluator': ('learning.search',),
    'history': ('learning.history',),
}


def groups(left,right):
    if left.a is not right.a:
        raise ValueError('interventions need sibling workspaces')
    check_inputs(left,right)
    l,r = left.learning,right.learning
    # Compare ordered votes because iteration order enters reflection.
    changed = dict(
        finite=left.session.events!=right.session.events,
        acquisition=(left.successes,left.numbers.library)!=(right.successes,right.numbers.library),
        votes=list(left.votes.items())!=list(right.votes.items()),
        method=(left.numbers.method,left.numbers.reflection)!=(right.numbers.method,right.numbers.reflection),
        sequences=left.series.save()!=right.series.save(),
        proofs=left.proofs!=right.proofs,
        local=l.local.log!=r.local.log,
        routing=l.log!=r.log or l.local.log!=r.local.log,
        evaluator=(l.search.examples,l.search.best,l.search.polarity,l.search.count,l.search.rng.getstate())!=
                  (r.search.examples,r.search.best,r.search.polarity,r.search.count,r.search.rng.getstate()),
        history=l.history.rows!=r.history.rows)
    active = {k:v for k,v in GROUPS.items() if changed[k]}
    # Version keys are source@tick. Never attach banks to a different clock.
    clocks = lambda x: {k:b.tick for k,b in x.local.banks.items()}
    if clocks(l)!=clocks(r):
        active.pop('routing',None)
        active.pop('local',None)
        active['local+routing'] = GROUPS['local']+GROUPS['routing']
    return active


def transplant(recipient,donor,paths):
    if recipient.a is not donor.a:
        raise ValueError('foreign arena')
    check_inputs(recipient,donor)
    # Assemble a temporary view, then clone the whole view in one operation
    # to preserve aliases between pending feedback and prediction records.
    view = copy(recipient)
    view.numbers = copy(recipient.numbers)
    view.learning = copy(recipient.learning)
    for path in paths:
        obj,src = view,donor
        if '.' in path:
            parent,path = path.split('.')
            obj,src = getattr(obj,parent),getattr(src,parent)
        setattr(obj,path,getattr(src,path))
    return clone(view)


def measure(w,blocks):
    result = run(w,blocks)
    work = {k:{name:value for name,value in metrics.items()
               if name in ('tests','work','reflection_work','expansions','cells','cell_reads')}
            for k,metrics in result['kinds'].items()}
    return dict(events=result['events'],grades=result['grades'],work=work,
                panel=result['kinds']['panel'].get('correct',0))


def trial(left,right,blocks,record,progress=None):
    parts = groups(left,right)
    def execute(recipient,donor,paths):
        w = transplant(recipient,donor,paths)
        outcome = measure(w,blocks)
        if w.queue:
            raise ValueError('incomplete measurement')
        return outcome
    base = execute(left,right,())
    alt = execute(right,left,())
    if (base['grades']!=record['base'] or alt['grades']!=record['alt'] or
        [base['panel'],alt['panel']]!=record['panel'] or alt['events']!=record['shadow_events']):
        raise ValueError('CP101 endpoint mismatch')
    # Include all components even if their signatures did not change.
    full = sum(GROUPS.values(),())
    both = [execute(left,right,full),execute(right,left,full)]
    for swapped,expected in zip(both,[alt,base]):
        if any(swapped[k]!=expected[k] for k in ('grades','panel','work')):
            raise ValueError('whole-state control failed')
    data = dict(step=record['step'],kind=record['kind'],block=record['block'],
                live=record['live'],alternative=record['alternative'],base=base,alt=alt,
                whole=[x['events'] for x in both],swaps={})
    if progress:
        progress('groups',list(parts))
    for name,paths in parts.items():
        data['swaps'][name] = dict(forward=execute(left,right,paths),
                                  reverse=execute(right,left,paths))
        if progress:
            progress('tested',name)
    return data
