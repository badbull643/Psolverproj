"""V131: bounded proof-fragment mining and validation-selected promotion.

No goal or subproof becomes a mathematical axiom. The miner consumes only
checked training DAGs. Each extracted cut is proved conditionally from its
explicit boundary, generalized across distinct source contexts, certified
abstractly and concretely invoked. A separate fixed validation partition
selects a portfolio; fresh transfers do not feed back into that selection.
"""
from dataclasses import dataclass,asdict,replace
from collections import defaultdict,Counter,deque
from functools import lru_cache
from itertools import combinations,permutations
import json
from . import agenda as A,planning as B,distill as F,definitions as D,procedures as V,contracts as C,proofopt as P,synthesis as Y,reasoning as R,terms as T,obligations as O,spaces as S
canonical=D.canonical
ERRORS=D.ERRORS

@dataclass(frozen=True,eq=False)
class Task:
    name:str
    context:object
    target:object
    positive:bool=True
    def __post_init__(self):
        if not isinstance(self.name,str) or not self.name or type(self.positive) is not bool or not isinstance(self.target,T.Node):raise ValueError('invalid curriculum task')
        self.context.validate();R.encode(self.target)
    def to_data(self):
        return dict(name=self.name,context=self.context.to_data(),target=R.encode(self.target),positive=self.positive)
    @classmethod
    def from_data(cls,d):
        t=cls(d['name'],O.context_from_data(d['context']),R.decode(d['target']),d['positive'])
        if canonical(t.to_data())!=canonical(d):raise ValueError('noncanonical task')
        return t
    def key(self):return canonical((self.context.to_data(),R.encode(self.target)))

@dataclass(frozen=True)
class Limits:
    fragment_steps:int=5
    fragment_trials:int=256
    alignment_trials:int=512
    candidates:int=16
    portfolio_size:int=2
    portfolios:int=128
    validation_depth:int=1
    validation_states:int=128
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()) or self.fragment_steps>V.MAX_STEPS or self.portfolio_size>4 or self.candidates>32:raise ValueError('invalid curriculum limits')

TRAIN_LIMITS=A.Limits(solutions=1,states=256,trials=1024,leaf_trials=128)
def partitions(*parts):
    names=set();keys=set()
    for part in parts:
        if type(part) is not tuple or not part or len(part)>16:raise ValueError('invalid curriculum partition')
        for t in part:
            if t.name in names or t.key() in keys:raise ValueError('partition overlap')
            names.add(t.name);keys.add(t.key())

def prove(task,grammar):
    d=A.descriptor(task.context,(task.target,),grammar,TRAIN_LIMITS);r=A.select(d)
    return dict(task=task.to_data(),descriptor=d,report=r)

def verify_source(row):
    t=Task.from_data(row['task']);d=json.loads(row['descriptor']);r=row['report']
    if d['context']!=t.context.to_data() or not R.same(R.decode(d['targets']),(t.target,)):raise ValueError('foreign training plan')
    B.verify_report(row['descriptor'],r)
    if r['bundle'] is not None:P.verify_bundle(r['bundle'])
    return t

def extract(bundle,inside,result):
    """Exact connected backward cut. Boundary includes *all* cited premises,
    including explicit sort links. Local proof may take intermediate facts
    as conditional input, but their provenance remains in the parent DAG."""
    P.verify_bundle(bundle);ctx=O.context_from_data(bundle['context'])
    steps=tuple(O.Step.from_data(s) for s in bundle['steps']);fs=O.replay(ctx,steps);n=len(ctx.assumptions)
    if type(inside) is not tuple or tuple(sorted(set(inside)))!=inside or result not in inside or any(type(i) is not int or not n<=i<len(fs) for i in inside):raise ValueError('invalid fragment cut')
    todo=[result];seen=set();boundary=set()
    while todo:
        i=todo.pop()
        if i not in inside:boundary.add(i);continue
        if i in seen:continue
        seen.add(i);todo.extend(steps[i-n].premises)
    if seen!=set(inside):raise ValueError('disconnected fragment')
    roots=tuple(sorted(boundary));local=O.FactContext(tuple(fs[i] for i in roots),ctx.numeric_symbols)
    m={i:j for j,i in enumerate(roots)};ss=[]
    for i in inside:
        st=steps[i-n];m[i]=len(roots)+len(ss)
        ss.append(O.Step(st.operation,None if st.source is None else m[st.source],st.arguments,tuple(m[j] for j in st.premises)))
    p=O.Program(local,tuple(ss),m[result])
    if not R.same(p.run(),fs[result]):raise ValueError('cut proof changed result')
    return dict(inside=list(inside),boundary=list(roots),result=result,program=p.to_data(),interior=result not in bundle['results'],derived_boundary=any(i>=n for i in roots))

def fragment_cuts(bundle,limit):
    n=len(O.context_from_data(bundle['context']).assumptions);steps=tuple(O.Step.from_data(s) for s in bundle['steps'])
    for j in range(n,n+len(steps)):
        queue=deque([(j,)]);seen={(j,)}
        while queue:
            cut=queue.popleft()
            if len(cut)>=2:yield cut,j
            if len(cut)>=limit:continue
            boundary={i for k in cut for i in steps[k-n].premises if i>=n and i not in cut}
            for i in sorted(boundary):
                nxt=tuple(sorted((*cut,i)))
                if nxt not in seen:seen.add(nxt);queue.append(nxt)

def group_key(rec):
    p=O.Program.from_data(rec['program'])
    # Coarse structural grouping: never a certificate. The generalizer and
    # abstract checker decide whether a recurrent family is actually valid.
    return (len(p.steps),tuple(sorted(Counter(s.operation for s in p.steps).items())),
            tuple(sorted(t.op for t in p.obligation.assumptions)),p.run().op)

def candidate_record(fragments,pair,anchor,alignment):
    fr=tuple(fragments[i] for i in pair);ps=tuple(O.Program.from_data(f['program']) for f in fr)
    examples=tuple(C.Example.from_program(p) for p in ps)
    body,roots=V.from_program(ps[anchor])
    if alignment[anchor]!=roots:raise ValueError('wrong anchor boundary')
    r=F.certify(examples,body,alignment,anchor);r['body']=body.to_data()
    return dict(fragments=list(pair),record=r)

class Miner:
    def __init__(self,sources,limits=Limits(),exclude=()):
        self.sources=sources;self.limits=limits;self.fragments=[];self.candidates=[];self.reasons=set()
        self.cut_trials=0;self.align_trials=0;self.groups=0;self._run(exclude)
    def _run(self,exclude):
        groups=defaultdict(list);contexts=[]
        for k,row in enumerate(self.sources):
            t=verify_source(row);contexts.append(canonical(t.context.to_data()))
            b=row['report']['bundle']
            if b is None:continue
            for cut,j in fragment_cuts(b,self.limits.fragment_steps):
                if self.cut_trials>=self.limits.fragment_trials:self.reasons.add('fragment_budget');break
                self.cut_trials+=1
                try:rec=extract(b,cut,j);p=O.Program.from_data(rec['program']);V.from_program(p)
                except S.SearchIncomplete:self.reasons.add('concrete_instance_budget');continue
                except ERRORS:continue
                rec['source']=k;groups[group_key(rec)].append(len(self.fragments));self.fragments.append(rec)
        self.groups=len(groups);found={}
        # Recurrent structural families only; a pair must come from distinct
        # original source contexts, not two cuts from the same training proof.
        for key,ids in sorted(groups.items(),key=lambda kv:(-len(kv[1]),kv[0])):
            for pair in combinations(ids,2):
                a,b=(self.fragments[i] for i in pair)
                if contexts[a['source']]==contexts[b['source']]:continue
                ps=tuple(O.Program.from_data(f['program']) for f in (a,b))
                for anchor in (0,1):
                    _,ix=V.from_program(ps[anchor]);other=1-anchor
                    tags=tuple(ps[anchor].obligation.assumptions[i].op for i in ix)
                    for perm in permutations(range(len(ps[other].obligation.assumptions))):
                        if self.align_trials>=self.limits.alignment_trials:self.reasons.add('alignment_budget');break
                        self.align_trials+=1
                        if tuple(ps[other].obligation.assumptions[i].op for i in perm)!=tags:continue
                        aligned=(ix,perm) if anchor==0 else (perm,ix)
                        try:r=candidate_record(self.fragments,pair,anchor,aligned);d=D.GuardedDefinition.create(r['record']['certificate'])
                        except S.SearchIncomplete:self.reasons.add('concrete_instance_budget');continue
                        except ERRORS:continue
                        if d.name in exclude:continue
                        if d.name not in found:found[d.name]=dict(definition=d.to_data(),evidence=[r],sources=sorted({a['source'],b['source']}))
                        else:
                            rec=found[d.name];rec['sources']=sorted(set(rec['sources'])|{a['source'],b['source']})
                            if r not in rec['evidence']:rec['evidence'].append(r)
                    if 'alignment_budget' in self.reasons:break
                if 'alignment_budget' in self.reasons:break
            if 'alignment_budget' in self.reasons:break
        for r in found.values():r['distinct_contexts']=len({contexts[i] for i in r['sources']})
        ordered=sorted(found.values(),key=lambda r:(-r['distinct_contexts'],r['definition']['certificate']['costs']['steps'],r['definition']['name']))
        if len(ordered)>self.limits.candidates:self.reasons.add('candidate_budget')
        self.candidates=ordered[:self.limits.candidates]
    def to_data(self):
        return dict(fragments=self.fragments,candidates=self.candidates,stats=dict(cuts=self.cut_trials,groups=self.groups,alignments=self.align_trials,reasons=sorted(self.reasons)))

def verify_mining(sources,data):
    tasks=[verify_source(r) for r in sources];fr=data['fragments']
    for f in fr:
        k=f['source']
        if not V.index(k,len(tasks)):raise ValueError('foreign fragment source')
        b=sources[k]['report']['bundle']
        if b is None:raise ValueError('unproved fragment source')
        expected=extract(b,tuple(f['inside']),f['result']);expected['source']=k
        if canonical(expected)!=canonical(f):raise ValueError('forged fragment')
    seen=set()
    for r in data['candidates']:
        q=D.GuardedDefinition.from_data(r['definition']);source_ids=set()
        if q.name in seen or not r['evidence']:raise ValueError('duplicate or unsupported candidate')
        seen.add(q.name)
        for e in r['evidence']:
            pair=tuple(e['fragments'])
            if len(pair)!=2 or any(not V.index(i,len(fr)) for i in pair):raise ValueError('invalid family')
            a,b=(fr[i]['source'] for i in pair)
            if tasks[a].context.to_data()==tasks[b].context.to_data():raise ValueError('non-distinct proof family')
            source_ids.update((a,b));x=e['record']
            # Full boundary permutations are mandatory, never drop a guard.
            alignment=tuple(tuple(ix) for ix in x['alignment']);anchor=x['anchor']
            if not V.index(anchor,2) or len(alignment)!=2 or any(tuple(sorted(ix))!=tuple(range(len(O.Program.from_data(fr[j]['program']).obligation.assumptions))) for ix,j in zip(alignment,pair)):raise ValueError('bad family alignment')
            expected=candidate_record(fr,pair,anchor,alignment)
            if canonical(expected)!=canonical(e) or canonical(x['certificate'])!=q.certificate:raise ValueError('forged candidate evidence')
        if sorted(source_ids)!=r['sources'] or len({canonical(tasks[i].context.to_data()) for i in source_ids})!=r['distinct_contexts']:raise ValueError('forged recurrence count')
    return True

def with_definitions(grammar,new):
    defs=tuple({d.name:d for d in (*grammar.definitions,*new)}.values())
    return replace(grammar,definitions=defs)
def forward_grammar(grammar):
    return replace(grammar,planning=False,agenda=False,context_dispatch=False,adaptive_policy="",action_guidance="",plan_requests=())

def proof_cost(p,path):
    # Extract actual used root indices, not all local premises.
    used=set();todo=[p.result];roots=set();n=len(p.obligation.assumptions)
    while todo:
        i=todo.pop()
        if i<n:roots.add(i);continue
        if i in used:continue
        used.add(i);todo.extend(p.steps[i-n].premises)
    return dict(steps=len(used),work=sum(P.WEIGHTS[p.steps[i-n].operation] for i in used),information=len(roots),actions=len(path))
def evaluate(task,grammar,limits):
    g=forward_grammar(grammar)
    r=Y.synthesize(Y.Goal(task.context,'fact',task.target),{},g,max_depth=limits.validation_depth,max_states=limits.validation_states)
    p=r.program;cost=None
    if p is not None:
        if not R.same(p.run(),task.target):raise ValueError('wrong validation conclusion')
        cost=proof_cost(p,r.path)
    return dict(task=task.to_data(),result=r.to_data(),cost=cost)

def verify_evaluation(task,grammar,limits,e):
    if canonical(e['task'])!=canonical(task.to_data()):raise ValueError('wrong evaluation task')
    g=forward_grammar(grammar);goal=Y.Goal(task.context,'fact',task.target);r=e['result']
    if not R.same(R.decode(r['query']),Y.query(goal,{},g,limits.validation_depth,limits.validation_states)):raise ValueError('foreign evaluation query')
    if r['program'] is None:
        if e['cost'] is not None or R.decode(r['path']) is not None or r['status'] not in ('no_program_within_depth','budget_exhausted'):raise ValueError('forged negative evaluation')
        # A negative is only an observed bounded-search status. Reproducibility
        # is checked by the ordinary query/search separately.
        return True
    p=O.Program.from_data(r['program']);path=R.decode(r['path'])
    if r['status']!='proved_fact' or p.obligation.to_data()!=task.context.to_data() or not R.same(p.run(),task.target) or type(path) is not tuple or len(path)>limits.validation_depth:raise ValueError('invalid validation proof')
    state=Y.replay_path(task.context,path,Y.goal_grammar(goal,g));i=Y.result_for(goal,state,{})
    if i is None or canonical(Y._program(task.context,state,i).to_data())!=canonical(p.to_data()):raise ValueError('validation path disagrees')
    if canonical(proof_cost(p,path))!=canonical(e['cost']):raise ValueError('forged validation cost')
    return True

def metrics(evals,selected):
    positives=[e for e in evals if e['task']['positive']]
    proved=[e for e in positives if e['cost'] is not None]
    negatives=[e for e in evals if not e['task']['positive']]
    return dict(covered=len(proved),positive_total=len(positives),negative_proofs=sum(e['cost'] is not None for e in negatives),negative_budget_open=sum(e['result']['status']=='budget_exhausted' for e in negatives),
                work=sum(e['cost']['work'] for e in proved),information=sum(e['cost']['information'] for e in proved),actions=sum(e['cost']['actions'] for e in proved),
                steps=sum(e['cost']['steps'] for e in proved),size=len(selected),library_work=sum(D.costs(d.procedure)['work'] for d in selected),
                budget_open=sum(e['result']['status']=='budget_exhausted' for e in evals))
def rank(m):
    return (m['negative_proofs'],m['negative_budget_open'],m['positive_total']-m['covered'],m['work'],m['information'],m['actions'],m['size'],m['library_work'])

class PortfolioSpace(S.Space):
    finite=True
    kind='validation-scored definition portfolios'
    def __init__(self,data):
        d=json.loads(data);g=Y.Grammar.from_data(d['grammar']);tasks=tuple(Task.from_data(t) for t in d['validation'])
        defs=tuple(D.GuardedDefinition.from_data(x) for x in d['definitions']);limits=Limits(**d['limits'])
        self.records=[];self.reasons=[]
        for n in range(min(len(defs),limits.portfolio_size)+1):
            for ix in combinations(range(len(defs)),n):
                if len(self.records)>=limits.portfolios:self.reasons=['portfolio_budget'];break
                selected=tuple(defs[i] for i in ix);ev=[evaluate(t,with_definitions(g,selected),limits) for t in tasks]
                m=metrics(ev,selected)
                self.records.append(dict(indices=list(ix),definitions=[x.name for x in selected],evaluations=ev,metrics=m))
            if self.reasons:break
        self.rows=tuple((i,rank(r['metrics'])) for i,r in enumerate(self.records))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
def portfolio_descriptor(grammar,defs,validation,limits):
    return canonical(dict(grammar=grammar.to_data(),definitions=[d.to_data() for d in defs],validation=[t.to_data() for t in validation],limits=asdict(limits)))
@lru_cache(maxsize=4)
def portfolio_space(data):return PortfolioSpace(data)
def domain(data):return T.Node('dom_curriculum_portfolios',T.wrap(data))
def portfolio(data):
    from .evaluate import witness_term
    sp=portfolio_space(data);x=T.var('_portfolio');d=domain(data);pred=(x[1][0]==0)&(x[1][1]==0)
    q=T.minimum(x,d,x[1],pred);score=T.fast(q)({})
    r=dict(query=R.encode(q),score=R.encode(score),evaluated=len(sp.rows),reasons=sp.reasons,records=sp.records,selected=None)
    if score is None:return dict(r,status='no_safe_portfolio')
    w=T.exists(x,d,pred&(x[1]==T.wrap(score)));row=witness_term(w,{})['witness']
    return dict(r,status='best_recorded' if sp.reasons else 'minimum_in_recorded_portfolios',witness_query=R.encode(w),witness=R.encode(row),selected=sp.records[row[0]])

def verify_portfolio(data,report):
    d=json.loads(data);g=Y.Grammar.from_data(d['grammar']);tasks=tuple(Task.from_data(t) for t in d['validation'])
    defs=tuple(D.GuardedDefinition.from_data(x) for x in d['definitions']);limits=Limits(**d['limits'])
    subsets=[ix for n in range(min(len(defs),limits.portfolio_size)+1) for ix in combinations(range(len(defs)),n)]
    expected=subsets[:limits.portfolios]
    if len(report['records'])!=len(expected) or report['evaluated']!=len(expected) or report['reasons']!=(['portfolio_budget'] if len(subsets)>len(expected) else []):raise ValueError('forged enumeration')
    for ix,r in zip(expected,report['records']):
        selected=tuple(defs[i] for i in ix)
        if list(ix)!=r['indices'] or r['definitions']!=[q.name for q in selected] or len(r['evaluations'])!=len(tasks):raise ValueError('wrong portfolio record')
        for t,e in zip(tasks,r['evaluations']):verify_evaluation(t,with_definitions(g,selected),limits,e)
        if canonical(metrics(r['evaluations'],selected))!=canonical(r['metrics']):raise ValueError('forged portfolio costs')
    valid=[(rank(r['metrics']),i) for i,r in enumerate(report['records']) if r['metrics']['negative_proofs']==0 and r['metrics']['negative_budget_open']==0]
    if not valid:
        if report['selected'] is not None or R.decode(report['score']) is not None:raise ValueError('unsafe promotion')
        return True
    score,i=min(valid)
    if not R.same(score,R.decode(report['score'])) or canonical(report['records'][i])!=canonical(report['selected']):raise ValueError('incorrect selected portfolio')
    return True


def run_round(train,validation,grammar,limits=Limits()):
    partitions(train,validation)
    if not all(t.positive for t in train) or not any(t.positive for t in validation):raise ValueError('training/validation must have positive tasks')
    sources=[prove(t,grammar) for t in train]
    miner=Miner(sources,limits,tuple(d.name for d in grammar.definitions));mined=miner.to_data()
    defs=tuple(D.GuardedDefinition.from_data(c['definition']) for c in mined['candidates'])
    d=portfolio_descriptor(grammar,defs,validation,limits);r=portfolio(d)
    selected=tuple(defs[i] for i in r['selected']['indices']) if r['selected'] is not None else ()
    return dict(train=[t.to_data() for t in train],validation=[t.to_data() for t in validation],grammar=grammar.to_data(),limits=asdict(limits),
                sources=sources,mining=mined,portfolio_descriptor=d,portfolio=r,promoted=D.Library(selected).to_data())

def transfer(round_data,tasks):
    train=tuple(Task.from_data(t) for t in round_data['train']);val=tuple(Task.from_data(t) for t in round_data['validation']);partitions(train,val,tasks)
    grammar=Y.Grammar.from_data(round_data['grammar']);new=D.Library.from_data(round_data['promoted']).definitions;limits=Limits(**round_data['limits'])
    # Separate untouched test goals, evaluated only after the selection.
    base=[evaluate(t,grammar,limits) for t in tasks];prom=[evaluate(t,with_definitions(grammar,new),limits) for t in tasks]
    agenda_base=[prove(t,grammar) for t in tasks]
    agenda=[prove(t,with_definitions(grammar,new)) for t in tasks]
    # Deeper baseline distinguishes proof compression from mathematical
    # capability: one-action failure is not a claim of no theorem.
    deeper=[evaluate(t,grammar,replace(limits,validation_depth=max(6,limits.validation_depth),validation_states=max(512,limits.validation_states))) for t in tasks if t.positive]
    return dict(tasks=[t.to_data() for t in tasks],baseline=base,promoted=prom,agenda_baseline=agenda_base,agenda=agenda,deeper_baseline=deeper,
                baseline_metrics=metrics(base,()),promoted_metrics=metrics(prom,new))
def verify_round(r):
    train=tuple(Task.from_data(t) for t in r['train']);val=tuple(Task.from_data(t) for t in r['validation']);partitions(train,val)
    g=Y.Grammar.from_data(r['grammar']);limits=Limits(**r['limits'])
    if [a['task'] for a in r['sources']]!=r['train']:raise ValueError('training partition mismatch')
    for a in r['sources']:
        t=Task.from_data(a['task'])
        if a['descriptor']!=A.descriptor(t.context,(t.target,),g,TRAIN_LIMITS):raise ValueError('foreign source grammar or limits')
    verify_mining(r['sources'],r['mining'])
    defs=tuple(D.GuardedDefinition.from_data(a['definition']) for a in r['mining']['candidates'])
    d=portfolio_descriptor(g,defs,val,limits)
    if d!=r['portfolio_descriptor']:raise ValueError('foreign portfolio descriptor')
    verify_portfolio(d,r['portfolio'])
    if canonical(portfolio(d))!=canonical(r['portfolio']):raise ValueError('forged portfolio score')
    selected=r['portfolio']['selected'];lib=D.Library(tuple(defs[i] for i in selected['indices']) if selected else ())
    if lib.to_data()!=r['promoted']:raise ValueError('forged promotion')
    return lib
