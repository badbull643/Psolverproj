"""Adapt V178 cost-ordered grammar growth to *syntax only*.

The old search_expression generated typed expressions and evaluated each on a
finite row table. Only the structural budget composition is recovered here.
This module constructs syntax; it never evaluates candidates or reads a
mathematical carrier. The input's literals plus 0, 1 are the only scalar seeds.
"""
from itertools import product
from . import elementary as E, proof_rules as Q
from .grammar_budget import comps
from .program_kernel import Invalid
from .residual_unified import Stop

def grow(a,m,root,max_cost,max_terms):
    layers=[[] for _ in range(max_cost+1)]
    seen=set()
    def admit(t,k):
        m.pay('syntax_candidate')
        if t in seen:return
        if len(seen)>=max_terms:raise Stop('syntax term cap')
        seen.add(t);layers[k].append(t)
    for v in (0,1):admit(Q.const(a,v),0)
    for _,t in Q.sites(root):
        m.pay('syntax_seed_site')
        if t.op!='term/const':continue
        try:
            if E.sort(Q.literal(a,t))=='N':admit(t,0)
        except Invalid:continue
    # The grammar is the approved arithmetic signatures, not a table of
    # methods or domain-specific candidate operations. No semantic pruning.
    for k in range(1,max_cost+1):
        for op,(ins,out) in E.SIGNATURES.items():
            if out!='N' or ins!='NN':continue
            for ks in comps(k-1,len(ins)):
                for args in product(*(layers[i] for i in ks)):
                    admit(a.call('term/'+op,*args),k)
    return a.seq(*(t for layer in layers for t in layer)),tuple(len(q) for q in layers)
