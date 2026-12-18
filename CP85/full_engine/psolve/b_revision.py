"""Optimize the search program against recorded work. No mathematical labels."""
from collections import Counter
from .b_rebuild import trial,proposals,Research,wire,restore


def schedules(state,cap):
    """Synthesize bounded schedules from the final generator DAG and
    observed successes. Spend leftover work on the preceding strategy."""
    generators=[p for p in state.plan[1:] if p[0]!='copy']
    yield ('chain',*generators)
    learned=[p for p in generators if p[0]!='generate']
    yield ('chain',*learned)
    hits=Counter()
    for *_,job in state.events:
        if job: hits[job]+=1
    for preference in (False,True):
        pool=sorted(generators,key=lambda j:(preference and j[0]=='generate',-hits[j]))
        for fraction in (1,4,16):
            # Divide the prefix between jobs then resume their iterators.
            budget=max(1,cap//(len(pool)*fraction))
            head=[('slice',job,0,budget) for job in pool]
            tail=[('slice',job,budget,None) for job in pool]
            yield ('chain',*head,*tail)


def optimize(state,cap):
    # Reconstruct the earlier working sets. Avoid giving a row access to
    # its own solution as a source. Later templates can encode training data.
    cases=[]
    for data,attempt,v,goal,cost,job in state.events:
        if job: cases.append((data,v))
    records=[]
    for candidate in schedules(state,cap):
        wins=spent=0
        for data,v in cases:
            available=state.bank[:v]
            # Filter templates with future source references.
            plan=restrict(candidate,v)
            model,cost,_=trial(data,available,plan,cap)
            wins+=int(model is not None)
            spent+=cost
        records.append((wins,spent,candidate))
    winner=max(range(len(records)),key=lambda j:(records[j][0],-records[j][1]))
    return records[winner][2],tuple(records)


def restrict(plan,v):
    def available(x):
        if not isinstance(x,tuple): return True
        if x and x[0]=='read' and x[1]>=v: return False
        return all(available(y) for y in x)
    return ('chain',*(job for job in plan[1:] if available(job)))
