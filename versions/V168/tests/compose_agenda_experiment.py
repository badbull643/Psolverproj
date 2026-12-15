"""Frozen V141 typed agenda, distillation, finite transport, paid-use ablation."""
from pathlib import Path
import json,hashlib,time,statistics
from psolve import compose_agenda as A,composition as C,terms as T,reasoning as R
from psolve.spec import Spec
ROOT=Path('runs/v141_development');FIXTURE=Path('tests/fixtures/v141_agenda_composition.json')
OLD=Path('runs/v140_development/composition_experiment.json')
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def path(n):
    for d in ('encodings_T','tests/frontier_encodings','tests/composition_encodings','tests/agenda_composition_encodings'):
        x=Path(d,n+'.py')
        if x.exists():return x
    raise ValueError(n)
def ctx(row,f):return A.context(Spec(str(path(row['encoding']))).term,row['parameters'],f['assignment_cap'])
def sl(f):return {k:f[k] for k in ('max_cost','register_cap','trial_cap','agenda_cap')}
def ol(f):return dict(node_cap=f['search_cap'],count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed'])
def literal(c,cap):
    t=c.source;p=c.parameters;D=T.fast(t.args[1])(p)
    if D.size()>cap:return None,False
    f=T.fast(t.args[-1]);s=t.args[0].args[0];xs=[S for S in D if f(dict(p,**{s:S}))]
    if t.op=='count':return len(xs),True
    if t.op=='exists':return bool(xs),True
    if t.op=='forall':return len(xs)==D.size(),True
    if t.op=='setof':return frozenset(xs),True
    score=T.fast(t.args[2]);v=[score(dict(p,**{s:S})) for S in xs]
    return ((min(v) if v else None) if t.op=='minimum' else (max(v) if v else None) if t.op=='maximum' else sum(v)),True
def case(row,f,program,old=None):
    c=ctx(row,f);start=time.process_time_ns();cert=A.certificate(c,program);cpu=time.process_time_ns()-start;A.verify(cert)
    res=A.optimize(c,cert,**ol(f));lit,done=literal(c,f['check_cap']);ordinary=None
    D=T.fast(c.source.args[1])(c.parameters);new=R.decode(cert['projected'])
    if D.size()<=f['ordinary_equivalence_cap']:
        ordinary=C.eval_term(C.relation(c.source,new),c.parameters);assert ordinary is True
        assert R.same(C.eval_term(new,c.parameters),lit)
    if done and res is not None:
        if res['status']=='infeasible_checked':assert lit is None
        else:
            assert res['lower']<=lit<=res['upper']
            if res['status']=='exact':assert lit==res['lower']
    prior=None
    if old is not None:
        assert R.decode(cert['candidate_rows'])==R.decode(old['supports'])
        assert res==old['result'];prior=True
    n=len(R.decode(cert['candidate_rows']))
    print(row['encoding'],row['parameters'],'rows',n,'literal',lit if done else 'not exhausted','result',None if res is None else (res['status'],res['lower'],res['upper']),'prior',prior,'cpu',round(cpu/1e9,3),flush=True)
    return dict(encoding=row['encoding'],parameters=row['parameters'],encoding_sha256=digest(path(row['encoding'])),certificate=cert,result=res,literal=R.encode(lit),literal_completed=done,
                ordinary_equivalence=ordinary,prior_equal=prior,construction_cpu_ns=cpu)
def choose(s,c):
    q=s['selected']
    if q is None:raise AssertionError('agenda found no goal')
    program=A.distill(c,R.decode(q['expr']))
    assert len(R.decode(program['body']['code']))==q['cost']
    return program
def materialized(c,cert):
    outer,inner,polarity=cert['signature'];p=T.member(c.x,c.source.args[0])
    if not polarity:p=~p
    return getattr(T,outer)(c.r,T.wrap(R.decode(cert['candidate_rows'])),getattr(T,inner)(c.x,c.r,p))
def acquisition_rows(f,part,tag,program):
    """Fresh paid preparation plus proof recheck, compile, repeat queries.
    Measured timing is descriptive; identical truth vectors required."""
    out=[]
    for row in part:
        c=ctx(row,f);table=A.literal_table(c,4096);s=c.source.args[0].args[0]
        for n in f['timing_queries']:
            subsets=[table[j%len(table)][0] for j in range(n)]
            for rep in range(f['timing_repeats']):
                results={};times={}
                for mode in (('original','prepared') if rep%2==0 else ('prepared','original')):
                    start=time.process_time_ns()
                    if mode=='original':fn=T.fast(c.source.args[-1])
                    else:
                        cert=A.certificate(c,program);A.verify(cert);fn=T.fast(materialized(c,cert))
                    results[mode]=tuple(bool(fn(dict(c.parameters,**{s:S}))) for S in subsets)
                    times[mode]=time.process_time_ns()-start
                assert results['original']==results['prepared']==tuple(table[j%len(table)][1] for j in range(n))
                out.append(dict(tag=tag,encoding=row['encoding'],parameters=row['parameters'],queries=n,repeat=rep,**times))
    return out
def gate(f,rows):
    thresholds={}
    for tag in ('universal','fiber'):
        rs=[r for r in rows if r['tag']==tag];names=sorted({(r['encoding'],json.dumps(r['parameters'],sort_keys=True)) for r in rs})
        wins={}
        for n in f['timing_queries']:
            wins[n]=all(statistics.median(r['prepared'] for r in rs if r['queries']==n and (r['encoding'],json.dumps(r['parameters'],sort_keys=True))==c)<
                        statistics.median(r['original'] for r in rs if r['queries']==n and (r['encoding'],json.dumps(r['parameters'],sort_keys=True))==c) for c in names)
        threshold=next((n for n in f['timing_queries'] if all(wins[k] for k in f['timing_queries'] if k>=n)),None)
        thresholds[tag]=dict(threshold=threshold,wins={str(k):v for k,v in wins.items()})
    return thresholds
def summary(f,rows,g):
    out={}
    for tag in g:
        threshold=g[tag]['threshold'];rs=[r for r in rows if r['tag']==tag]
        # Sum paired per-context/query medians; decision only from training.
        keys={(r['encoding'],json.dumps(r['parameters'],sort_keys=True),r['queries']) for r in rs}
        sums=dict(original=0,prepared=0,gated=0,purchases=0)
        for c,p,n in sorted(keys):
            group=[r for r in rs if r['encoding']==c and json.dumps(r['parameters'],sort_keys=True)==p and r['queries']==n]
            a=statistics.median(r['original'] for r in group);b=statistics.median(r['prepared'] for r in group)
            buy=threshold is not None and n>=threshold
            sums['original']+=a;sums['prepared']+=b;sums['gated']+=b if buy else a;sums['purchases']+=int(buy)
        out[tag]=sums
    return out
def main():
    f=read(FIXTURE)
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert d==digest(Path(p))
    searches={};programs={};train=[];validated=[]
    for tag in ('universal','fiber'):
        rows=f[tag+'_train'];cs=[ctx(r,f) for r in rows]
        start=time.process_time_ns();s=A.search(cs,**sl(f));elapsed=time.process_time_ns()-start
        program=choose(s,cs[0]);searches[tag]=dict(result=s,search_cpu_ns=elapsed);programs[tag]=program
        print('agenda',tag,'trials',s['trials'],'expanded',s['expanded'],'goals',s['goals'],'exact_matches',len(s['valid']),'actions',s['selected']['cost'],'score',s['score'],'reasons',s['reasons'],flush=True)
        for row in rows:train.append(case(row,f,program))
        for row in f[tag+'_validation']:validated.append(case(row,f,program))
    # Only after training and frozen selection are the historical reference
    # supports examined, or the original C11 instances opened.
    old=read(OLD)
    prior=[case(row,f,programs['universal'],row) for row in old['prior']]
    fibers=[case(row,f,programs['fiber']) for row in f['fiber_transfer']]
    control=f['different_quantifier_control'];c=ctx(control,f)
    try:A.certificate(c,programs['fiber'])
    except A.Unsupported as e:negative=dict(encoding=control['encoding'],parameters=control['parameters'],reason=str(e))
    else:raise AssertionError('wrong quantifier program certified')
    uns=[]
    for n in f['unsupported']:
        s=Spec(str(path(n)))
        try:A.context(s.term,s.params,f['assignment_cap'])
        except A.Unsupported as exc:uns.append(dict(encoding=n,reason=str(exc)))
        else:raise AssertionError('out-of-scope accepted')
    # Keep V140 local dependency composition as a separate inherited route.
    timing_train=[];timing_val=[]
    for tag in ('universal','fiber'):
        timing_train+=acquisition_rows(f,f[tag+'_train'],tag,programs[tag])
    g=gate(f,timing_train)
    for tag in ('universal','fiber'):
        timing_val+=acquisition_rows(f,f[tag+'_validation'],tag,programs[tag])
    sm=summary(f,timing_val,g)
    print('paid acquisition',g,sm,flush=True)
    result=dict(fixture_sha256=digest(FIXTURE),searches=searches,programs=programs,training=train,validation=validated,
                prior=prior,fiber_transfer=fibers,negative=negative,unsupported=uns,
                timing=dict(training=timing_train,validation=timing_val,gate=g,summary=sm))
    (ROOT/'agenda_experiment.json').write_text(json.dumps(result,separators=(',',':')))
    (ROOT/'distilled_programs.json').write_text(json.dumps(programs,indent=2))
if __name__=='__main__':main()
