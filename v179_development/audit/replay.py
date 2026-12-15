"""Post-run independent imperative finite evaluator, catalogue and proof replay."""
import copy,itertools,json,hashlib,operator,sys
from pathlib import Path
from psolve import growth as G,goal_search as S
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
OPS={'add':operator.add,'sub':operator.sub,'mul':operator.mul,'neg':operator.neg,
     'lt':operator.lt,'le':operator.le,'eq':operator.eq,'ne':operator.ne,
     'eq_i':operator.eq,'eq_b':operator.eq,'not':operator.not_,
     'pow':operator.pow,'mod':operator.mod,'floordiv':operator.floordiv,
     'abs':abs,'first':lambda x:x[0],'second':lambda x:x[1],
     'pair':lambda x,y:(x,y),'index':operator.getitem,
     'if_i':lambda p,a,b:a if p else b,'if_b':lambda p,a,b:a if p else b,
     'if':lambda p,a,b:a if p else b,'and':lambda *xs:all(xs),'or':lambda *xs:any(xs),
     'tuple':lambda *xs:tuple(xs)}
def literal(d):return tuple(literal(z) for z in d[1]) if d[0]=='tuple' else d[1]
def eval_term(d,env):
    kind,op,args=d
    assert kind=='term'
    if op=='const':return literal(args[0])
    if op=='var':return env[literal(args[0])]
    return OPS[op](*(eval_term(a,env) for a in args))
def eval_expr(e,row):
    tag,k,*args=e
    if tag=='arg':return row[k]
    if tag=='const':return G.decode_data(args[0])
    assert tag=='op'
    return OPS[k](*(eval_expr(a,row) for a in args))
def rows(task):
    return itertools.product(*(tuple(G.decode_data(x) for x in i['values']) for i in task['inputs']))
def independent(task,cert,reference=None):
    obs=[]
    for row in rows(task):
        env={'x'+str(i):v for i,v in enumerate(row)}
        result=eval_expr(cert['expansion'],row)
        if task['kind']=='design':
            env['result']=result
            assert eval_term(task['condition'],env) is True
            if reference is not None:assert G.decode_data(reference[len(obs)])==result
            obs.append(result)
        else:
            a,b,c=(eval_term(task[k],env) for k in ('antecedent','alternative','conclusion'))
            assert (not a or result) and (not(result or b) or c)
            obs.append((a,result,c))
    if task['kind']=='cut':
        assert any(l and not a for a,l,c in obs) and any(c and not l for a,l,c in obs)
    return len(obs)
def one(job,mode,path,prior,reference=None):
    task=read(ROOT/job['input']);before=read(path/'before.json');after=read(path/'after.json')
    assert before==prior
    defs,procs=G.validate_catalogue(before);G.validate_catalogue(after)
    proc=read(path/'process.json')
    active=mode not in ('v179-fixed','v179-name')
    expected=copy.deepcopy(before)
    if proc['exit_code']!=0 or proc['watchdog'] or not (path/'answer.json').exists():
        assert after==prior
        return after,dict(id=job['id'],mode=mode,kind=task['kind'],phase=job.get('phase'),status='process_failure',cpu=proc['cpu_user']+proc['cpu_system'],wall=proc['elapsed_seconds'])
    r=read(path/'answer.json')
    assert r['grammar_mode']==mode and r['task_digest']==G.digest(task)
    assert r['input_sha256']==hashlib.sha256((ROOT/job['input']).read_bytes()).hexdigest()
    assert r['before_catalogue']==G.digest(before) and r['after_catalogue']==G.digest(after)
    assert r['active_definitions']==(list(defs) if active else []) and r['active_procedures']==(list(procs) if active else [])
    cert=r['certificate'];n=0
    if cert:
        assert cert['task']==task and job.get('phase')!='negative'
        if task['kind']=='proof':
            evidence=G.verify_proof(cert)
            assert cert['active_procedures']==([p.core() for p in procs.values()] if active else [])
            new=G.promote_proof(cert,expected) if mode!='v179-fixed' else []
        else:
            evidence=G.verify_expression(cert)
            assert cert['definitions']==(list(defs.values()) if active else [])
            n=independent(task,cert,reference)
            new=G.promote_expression(cert,expected) if mode!='v179-fixed' else []
        assert evidence==r['verification'] and r['status']=='certified' and new==r['new_definitions']
    else:
        assert r['status']=='unresolved' and not r['new_definitions']
    assert G.canon(expected)==G.canon(after)
    s=r['stats']
    if task['kind']!='proof':
        assert s['paid_trials']==sum(s.get(k,0) for k in ('forward_candidate','probe_candidate','projection_scan','projection_tuple'))
        assert s['paid_trials']<=r['trial_cap']
    (path/'replay.json').write_text(json.dumps(dict(certificate_replay=bool(cert),independent_rows=n,catalogue_transition=True),indent=1))
    return after,dict(id=job['id'],mode=mode,kind=task['kind'],phase=job.get('phase'),status=r['status'],
        cpu=proc['cpu_user']+proc['cpu_system'],wall=proc['elapsed_seconds'],stats=s,independent_rows=n,
        names=cert['used_names'] if cert else [],grammar_cost=cert.get('grammar_cost') if cert else None,
        expanded_cost=cert.get('elementary_cost') if cert else None,new_names=r['new_definitions'],catalogue_size=len(after['entries']))
def aggregate(rr):
    return dict(total=len(rr),certified=sum(x['status']=='certified' for x in rr),
                transfer=sum(x['status']=='certified' and x['phase']=='transfer' for x in rr),
                failures=sum(x['status']=='process_failure' for x in rr),
                calls=sum(bool(x.get('names')) for x in rr),independent_rows=sum(x.get('independent_rows',0) for x in rr),
                cpu=sum(x['cpu'] for x in rr),wall=sum(x['wall'] for x in rr),
                **{k:sum(x.get('stats',{}).get(k,0) for x in rr) for k in ('paid_trials','trials','primitive_row_evaluations','contract_row_checks','forward_candidate','probe_candidate','projection_tuple','projection_scan','completed_projections','operand_rejections')})
def main():
    jobs=read(ROOT/'cases/jobs.json')
    refs=read(ROOT/'references.json')
    allrows=[];ag={}
    for mode in S.MODES:
        prior=G.empty();rr=[]
        for j in jobs:
            prior,x=one(j,mode,ROOT/'results'/mode/j['id'],prior,refs.get(j['id']))
            rr.append(x)
        allrows+=rr;ag[mode]=aggregate(rr)
        print(mode,ag[mode],flush=True)
    (ROOT/'summary.json').write_text(json.dumps(dict(aggregates=ag,rows=allrows),indent=1))
    dr=[]
    for cap in (30000,300000):
        for i in ('10','20'):
            j=dict(id=i,input='diagnostic_inputs/'+i+'.json')
            prior=read(ROOT/'diagnostic_inputs'/(i+'_before.json'))
            for mode in ('global','ordered','obligation'):
                _,x=one(j,mode,ROOT/('diagnostics_'+str(cap))/mode/i,prior)
                x['cap']=cap;dr.append(x)
    (ROOT/'diagnostic_summary.json').write_text(json.dumps(dr,indent=1))
    print('Replayed',len(allrows),'primary and',len(dr),'diagnostic records')
if __name__=='__main__':main()
