"""V130: lift independently replayed plans into re-certified contracts.

The body comes from a checked selected primitive DAG, not from new
definition-space search. Align used roots across distinct source contexts,
anti-unify, certify the body abstractly, and independently invoke each
source instance. Promotion is explicit and bounded, not autonomous.
"""
from dataclasses import dataclass,asdict
from itertools import permutations,product
from functools import lru_cache
import json
from . import agenda as A,planning as B,contracts as C,definitions as D,procedures as V,proofopt as P,terms as T,reasoning as R,obligations as O,spaces as S
canonical=D.canonical
ERRORS=D.ERRORS
@dataclass(frozen=True)
class Limits:
    alignments:int=256
    candidates:int=32
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()):raise ValueError('bad distillation limits')

def sources(items):
    if type(items) is not tuple or not 2<=len(items)<=4:raise ValueError('need two to four plan sources')
    examples=[];bodies=[];roots=[]
    for d,r in items:
        B.verify_report(d,r)
        if r['bundle'] is None:raise ValueError('unproved source plan')
        b=r['bundle'];out=P.verify_bundle(b);ctx=O.context_from_data(b['context'])
        p,ix=V.from_bundle(b)
        examples.append(C.Example(ctx,out));bodies.append(p);roots.append(ix)
    if len({canonical(e.context.to_data()) for e in examples})!=len(examples) or len({len(e.outputs) for e in examples})!=1:raise ValueError('require distinct aligned source contexts')
    return tuple(examples),tuple(bodies),tuple(roots)

def alignments(examples,roots,anchor):
    first=roots[anchor];tags=tuple(examples[anchor].context.assumptions[i].op for i in first)
    def gen(k,sofar):
        if k==len(examples):yield tuple(sofar);return
        if k==anchor:yield from gen(k+1,sofar+[first]);return
        e=examples[k];ix=roots[k]
        if len(ix)!=len(first):return
        for perm in permutations(ix):
            if tuple(e.context.assumptions[i].op for i in perm)==tags:yield from gen(k+1,sofar+[perm])
    yield from gen(0,[])

def certify(examples,body,alignment,anchor):
    _,ins,outs=C.generalize(examples,alignment);c=D.Contract(ins,outs)
    kept,cert=D.project(c,body)
    inv=[]
    for e,ix in zip(examples,alignment):
        indices=tuple(ix[i] for i in kept)
        instance=D.invoke(cert,e.context,indices)
        if not R.same(R.decode(instance['outputs']),e.outputs):raise ValueError('distilled body differs from source goal')
        inv.append(instance)
    return dict(anchor=anchor,alignment=[list(x) for x in alignment],kept=list(kept),certificate=cert,invocations=inv)

class Space(S.Space):
    finite=True
    kind='certified plan distillations'
    def __init__(self,items,limits):
        es,ps,roots=sources(items);self.trials=0;self.reasons=set();found={}
        for anchor,body in enumerate(ps):
            candidates=(body,V.optimize(body)[0])
            for ix in alignments(es,roots,anchor):
                if self.trials>=limits.alignments:self.reasons.add('alignment_budget');break
                self.trials+=1
                for p in candidates:
                    try:rec=certify(es,p,ix,anchor)
                    except S.SearchIncomplete:self.reasons.add('concrete_instance_budget');continue
                    except ERRORS:continue
                    key=canonical(rec['certificate'])
                    if key in found:continue
                    if len(found)>=limits.candidates:self.reasons.add('candidate_budget');break
                    rec['body']=p.to_data();found[key]=rec
                if 'candidate_budget' in self.reasons:break
            if self.reasons&{'candidate_budget','alignment_budget'}:break
        self.records=tuple(found[k] for k in sorted(found))
        self.rows=tuple((i,r['certificate']['costs']['steps'],r['certificate']['costs']['work'],r['certificate']['costs']['information']) for i,r in enumerate(self.records))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

def descriptor(items,limits=Limits()):
    return canonical(dict(items=[dict(descriptor=d,report=r) for d,r in items],limits=asdict(limits)))
@lru_cache(maxsize=8)
def distill_space(data):
    d=json.loads(data);return Space(tuple((a['descriptor'],a['report']) for a in d['items']),Limits(**d['limits']))
def domain(data):return T.Node('dom_distilled_definitions',T.wrap(data))
def select(data,objective='steps'):
    from .evaluate import witness_term
    if objective not in P.OBJECTIVES:raise ValueError('bad distill objective')
    sp=distill_space(data);x=T.var('_distill');d=domain(data);q=T.minimum(x,d,x[P.OBJECTIVES[objective]]);score=T.fast(q)({})
    r=dict(objective=objective,query=R.encode(q),score=score,trials=sp.trials,reasons=sorted(sp.reasons),candidates=len(sp.rows),selected=None)
    if score is None:return dict(r,status='unresolved_budget' if sp.reasons else 'no_distillation_in_grammar')
    w=T.exists(x,d,x[P.OBJECTIVES[objective]]==score);row=witness_term(w,{})['witness']
    return dict(r,status='certified_best_recorded' if sp.reasons else 'certified_minimum_in_grammar',witness_query=R.encode(w),witness=R.encode(row),selected=sp.records[row[0]])
def verify_record(data,rec):
    d=json.loads(data);es,ps,roots=sources(tuple((a['descriptor'],a['report']) for a in d['items']))
    a=rec['anchor']
    if not V.index(a,len(ps)):raise ValueError('invalid source body')
    p=V.Procedure.from_data(rec['body']);opt,_=V.optimize(ps[a])
    if canonical(p.to_data()) not in (canonical(ps[a].to_data()),canonical(opt.to_data())):raise ValueError('unrelated distilled body')
    ix=tuple(tuple(v) for v in rec['alignment'])
    if len(ix)!=len(es) or ix[a]!=roots[a] or any(len(q)!=len(r) or set(q)!=set(r) for q,r in zip(ix,roots)):raise ValueError('forged source alignment')
    expected=certify(es,p,ix,a);expected['body']=p.to_data()
    if canonical(expected)!=canonical(rec):raise ValueError('forged distilled record')
    return D.GuardedDefinition.create(rec['certificate'])
