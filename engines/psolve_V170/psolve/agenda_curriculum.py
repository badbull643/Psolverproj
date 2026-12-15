"""V132: select agenda-specific definition portfolios on held-out validation.

Training-mined candidates can be retained for forward synthesis even when
agenda evaluation rejects their activation. These measurements optimize a
bounded, first-witness strategy, not mathematical truth or wall-clock time.
"""
from dataclasses import replace
from itertools import combinations
from functools import lru_cache
import json
from . import agenda as A,curriculum as U,definitions as D,synthesis as Y,terms as T,reasoning as R,proofopt as P,spaces as S

canonical=D.canonical

def descriptor(grammar,defs,validation,limits=A.Limits(solutions=1,states=256,trials=1024,leaf_trials=128),capacity=2,max_portfolios=128):
    if not grammar.agenda or not grammar.context_dispatch:raise ValueError('context dispatch agenda required')
    U.partitions(validation)
    if not any(t.positive for t in validation):raise ValueError('positive validation task required')
    if type(capacity) is not int or not 0<=capacity<=4 or type(max_portfolios) is not int or not 1<=max_portfolios<=128:raise ValueError('invalid portfolio bounds')
    D.Library(defs)
    if {q.name for q in defs}&{q.name for q in grammar.definitions}:raise ValueError('candidate already active')
    return canonical(dict(grammar=grammar.to_data(),definitions=[d.to_data() for d in defs],validation=[t.to_data() for t in validation],limits=limits.__dict__,capacity=capacity,max_portfolios=max_portfolios))

def decode(data):
    d=json.loads(data);g=Y.Grammar.from_data(d['grammar']);defs=tuple(D.GuardedDefinition.from_data(x) for x in d['definitions'])
    tasks=tuple(U.Task.from_data(x) for x in d['validation']);limits=A.Limits(**d['limits'])
    if descriptor(g,defs,tasks,limits,d['capacity'],d['max_portfolios'])!=data:raise ValueError('noncanonical agenda portfolio')
    return d,g,defs,tasks,limits

def evaluate(task,grammar,limits):
    d=A.descriptor(task.context,(task.target,),grammar,limits)
    return dict(task=task.to_data(),descriptor=d,report=A.select(d))

def metrics(evals,selected):
    pos=[e['report'] for e in evals if e['task']['positive']]
    neg=[e['report'] for e in evals if not e['task']['positive']]
    proved=[r for r in pos if r['bundle'] is not None]
    stats=[e['report']['stats'] for e in evals]
    # Charge every full agenda probe, every leaf probe, and every additional
    # guard unification. Record index and closure operations separately;
    # these deterministic counts are not a model of elapsed time.
    return dict(covered=len(proved),positive_total=len(pos),negative_proofs=sum(r['bundle'] is not None for r in neg),
       negative_budget_open=sum(r['status']=='unresolved_budget' for r in neg),positive_budget_open=sum(r['status']=='unresolved_budget' for r in pos),
       proof_work=sum(r['bundle']['costs']['work'] for r in proved),
       proof_information=sum(r['bundle']['costs']['information'] for r in proved),
       trials=sum(s['trials'] for s in stats),leaf_trials=sum(s['leaf_trials'] for s in stats),
       guard_trials=sum(s.get('dispatch',{}).get('guard_trials',0) for s in stats),
       expanded=sum(s['expanded'] for s in stats),
       index_work=sum(sum(s.get('dispatch',{}).get(k,0) for k in ('indexed_features','index_lookups','closure_checks')) for s in stats),
       size=len(selected),library_work=sum(D.costs(q.procedure)['work'] for q in selected))

def rank(m):
    return (m['negative_proofs'],m['negative_budget_open'],m['positive_total']-m['covered'],m['proof_work'],m['proof_information'],
       m['trials']+m['leaf_trials']+m['guard_trials'],m['expanded'],m['index_work'],m['size'],m['library_work'])

def subsets(defs,capacity):
    return [ix for n in range(min(len(defs),capacity)+1) for ix in combinations(range(len(defs)),n)]

class PortfolioSpace(S.Space):
    finite=True
    kind='agenda-validation-scored definition portfolios'
    def __init__(self,data):
        d,g,defs,tasks,limits=decode(data);all_ix=subsets(defs,d['capacity']);self.records=[]
        self.reasons=['portfolio_budget'] if len(all_ix)>d['max_portfolios'] else []
        for ix in all_ix[:d['max_portfolios']]:
            selected=tuple(defs[i] for i in ix);active=U.with_definitions(g,selected)
            ev=[evaluate(t,active,limits) for t in tasks]
            self.records.append(dict(indices=list(ix),definitions=[q.name for q in selected],metrics=metrics(ev,selected),evaluations=ev))
        self.rows=tuple((i,rank(r['metrics'])) for i,r in enumerate(self.records))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

@lru_cache(maxsize=2)
def portfolio_space(data):return PortfolioSpace(data)
def domain(data):return T.Node('dom_agenda_portfolios',T.wrap(data))
def select(data):
    from .evaluate import witness_term
    sp=portfolio_space(data);x=T.var('_agenda_portfolio');d=domain(data);pred=(x[1][0]==0)&(x[1][1]==0)
    q=T.minimum(x,d,x[1],pred);score=T.fast(q)({})
    r=dict(query=R.encode(q),score=R.encode(score),records=sp.records,evaluated=len(sp.rows),reasons=sp.reasons,selected=None)
    if score is None:return dict(r,status='no_safe_portfolio')
    w=T.exists(x,d,pred&(x[1]==T.wrap(score)));row=witness_term(w,{})['witness']
    return dict(r,status='best_recorded' if sp.reasons else 'minimum_in_recorded_portfolios',witness_query=R.encode(w),witness=R.encode(row),selected=sp.records[row[0]])

def verify(data,report,reproduce=False):
    """Replay proof evidence and cost arithmetic; reproduce=True also reruns
    the search and ordinary query to verify runtime counters and statuses.
    """
    d,g,defs,tasks,limits=decode(data);all_ix=subsets(defs,d['capacity']);expected=all_ix[:d['max_portfolios']]
    if len(report['records'])!=len(expected) or report['evaluated']!=len(expected) or report['reasons']!=(['portfolio_budget'] if len(all_ix)>len(expected) else []):raise ValueError('wrong portfolio enumeration')
    for ix,record in zip(expected,report['records']):
        selected=tuple(defs[i] for i in ix);active=U.with_definitions(g,selected)
        if record['indices']!=list(ix) or record['definitions']!=[q.name for q in selected] or len(record['evaluations'])!=len(tasks):raise ValueError('wrong subset')
        for t,e in zip(tasks,record['evaluations']):
            if e['task']!=t.to_data() or e['descriptor']!=A.descriptor(t.context,(t.target,),active,limits):raise ValueError('wrong validation task')
            if not A.verify_report(e['descriptor'],e['report']):raise ValueError('invalid archive')
            r=e['report']
            if r['status'] not in ('proved_best_recorded','proved_minimum_in_archive','unresolved_budget','no_plan_in_grammar'):raise ValueError('unknown agenda status')
            if (r['bundle'] is not None)!=(r['status'] in ('proved_best_recorded','proved_minimum_in_archive')):raise ValueError('inconsistent status')
            if reproduce and canonical(A.select(e['descriptor']))!=canonical(r):raise ValueError('dispatch measurement differs')
        if metrics(record['evaluations'],selected)!=record['metrics']:raise ValueError('forged resource measurements')
    valid=[(rank(r['metrics']),i) for i,r in enumerate(report['records']) if r['metrics']['negative_proofs']==r['metrics']['negative_budget_open']==0]
    if not valid:
        if report['selected'] is not None or R.decode(report['score']) is not None or report['status']!='no_safe_portfolio':raise ValueError('unsafe promotion')
    else:
        score,i=min(valid)
        if not R.same(score,R.decode(report['score'])) or canonical(report['selected'])!=canonical(report['records'][i]):raise ValueError('incorrect portfolio winner')
        if report['status']!=('best_recorded' if report['reasons'] else 'minimum_in_recorded_portfolios'):raise ValueError('invalid selection status')
    if reproduce and canonical(select(data))!=canonical(report):raise ValueError('portfolio query differs')
    return True
