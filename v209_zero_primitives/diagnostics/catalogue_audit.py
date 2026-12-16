"""Examine concrete acquired B rule definitions, not names/primitive_only metadata."""
import collections,json,time
from pathlib import Path
from psolve import base_objects as O,residual_unified as U
ROOT=Path(__file__).resolve().parents[1]
a=O.Arena(U.Meter(1_000_000,time.monotonic()+20))
rows=[];host=collections.Counter()
def shape(x):
    return x.args[0].atom if x.op=='logic/app' else None
def walk(x):
    yield x
    for q in x.args:yield from walk(q)
for r in json.loads((ROOT/'catalogue.json').read_text()):
    n,head,gs,result=O.need(a.unpack(r['wire']),'definition/capability',4)
    hosts=[g.args[0].atom for g in gs.args if g.op=='goal/host']
    deps=[shape(g.args[0]) for g in gs.args if g.op in ('goal/request','goal/request-all')]
    proof_ops=[shape(q) for q in walk(result) if shape(q) and shape(q).startswith('proof/')]
    host.update(hosts)
    rows.append(dict(name=n.atom,head=shape(head),host_premises=hosts,request_heads=deps,proof_operations=proof_ops,primitive_only_metadata=r['primitive_only'],definition=O.show(a.unpack(r['wire']))))
# Overapproximate structural reachability. Every host-free rule that can close
# in terms of head-kind only contributes, even if exact unification could fail.
reached=set();changed=True
while changed:
    changed=False
    for r in rows:
        if not r['host_premises'] and all(p in reached for p in r['request_heads']) and r['head'] not in reached:
            reached.add(r['head']);changed=True
root_kinds=['task/evaluate','task/construct','task/dispatch-root']
host_free=[r for r in rows if not r['host_premises']]
strict_allowed={'proof/name','proof/subtask','proof/recursive-evaluate','proof/recursive-attained'}
strict=set();changed=True
while changed:
    changed=False
    for r in host_free:
        if set(r['proof_operations'])<=strict_allowed and all(p in strict for p in r['request_heads']) and r['head'] not in strict:
            strict.add(r['head']);changed=True
out=dict(total=len(rows),direct_host_dependency=len(rows)-len(host_free),host_free=len(host_free),host_free_leaf_rules=sum(not r['request_heads'] for r in host_free),host_free_wrappers=sum(bool(r['request_heads']) for r in host_free),host_operations=host,distinct_host_operations=len(host),host_free_reachable_task_heads=sorted(reached),strict_reachable_task_heads=sorted(strict),root_kinds=root_kinds,root_reachable_host_off=sorted(reached.intersection(root_kinds)),root_reachable_strict=sorted(strict.intersection(root_kinds)),rules=rows)
(ROOT/'diagnostics/catalogue_audit.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='rules'},indent=2))
