"""Exact frontier recurrence for arbitrary weighted forbidden-set relations.
A processed coordinate survives only until the last future incidence.
No restriction to pair edges, distance rules, or uniform weights.
"""
from . import program_kernel as K,residual_unified as U,transform_core as C

def run(mask,edges,weights,order,m):
    vs=list(C.members(mask))
    if any(type(v)is not int for v in order) or sorted(order)!=vs:raise K.Invalid('frontier order not a permutation')
    rank={v:k for k,v in enumerate(order)}
    ending=[[] for _ in order];last=list(range(len(order)))
    for edge in edges:
        m.pay('frontier_hyperedge')
        if not edge or edge&~mask:raise K.Invalid('foreign forbidden set')
        inds=[rank[v] for v in C.members(edge)];q=max(inds);ending[q].append(edge)
        for k in inds:last[k]=max(last[k],q)
    # Forget every processed variable at its last incidence.
    drop=[0]*len(order)
    for k,v in enumerate(order):drop[last[k]]|=1<<v
    table={0:0};peak=1
    for k,v in enumerate(order):
        bit=1<<v;forget=~drop[k];out={};ws=weights[v];es=ending[k]
        for s,z in table.items():
            m.pay('hyper_frontier_state')
            a=s&forget
            if a not in out or z>out[a]:out[a]=z
            b=s|bit
            # Every newly completed forbidden set contains v; previous
            # forbidden sets are already excluded by the prefix invariant.
            m.pay('hyper_frontier_transition',1+len(es)//8)
            if any(b&h==h for h in es):continue
            c=b&forget;val=z+ws
            if c not in out or val>out[c]:out[c]=val
        table=out;peak=max(peak,len(table))
    if set(table)!={0}:raise K.Invalid('unclosed frontier')
    return table[0],peak
