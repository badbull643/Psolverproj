"""Exposed structural variants. Not a representative or held-out cohort.

Retain all variants, including identical outcomes; this is a path-exercise
grid, not an improvement-rate estimate.
"""
import json
from itertools import product
from tranche6_controls import alternate,events,comparison,until,has

rows=[]
for syntax,endpoint,extra in product((1,2),(1,2,3),(0,1,2)):
    e=comparison(alternate(endpoint,extra,syntax))
    selection=e.meta_selection
    active=has(e,'policy_activated')
    if active:until(e,lambda e:has(e,'policy_rollback'))
    rows.append(dict(syntax_cost=syntax,endpoint=endpoint,extra_conjunction_position=extra,
        decision=selection.args[4].atom,activated=active,rollback=has(e,'policy_rollback'),
        expansions=e.expansions,outer_paid=e.m.paid,
        trials=[{k:v for k,v in t.items() if k!='report'} for t in events(e,'policy_trial_observed')]))
print(json.dumps(dict(scope='exploratory exposed wiring variants; structurally duplicated outcomes; no held-out problems',
    supplied_mathematical_library=False,primary_discovery=False,rows=rows),indent=2))
