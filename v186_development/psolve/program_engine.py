"""V186 program discovery, abstraction, reuse and replay.

An executable program is a list of checked elimination instructions or
calls to abstract relative-address subprograms. The VM never trusts
the planner, macro matching signatures, training outcomes or estimates.
"""
import argparse, collections, json, time
from . import mission as M, mission_engine as E, reasoning as R, residual_unified as U
from . import program_kernel as K, open_growth as O, literal_eval as L

def empty():return {'schema':'v186-programs','entries':[],'index':{}}
def prepare(cat):
    # Built once during learning. The runtime verifies only called programs;
    # the index is merely a suggestion and cannot affect correctness.
    idx=collections.defaultdict(list)
    for entry in cat['entries']:idx[K.digest(entry['body'][0]['signature'])].append(entry)
    for es in idx.values():es.sort(key=lambda e:(-e['uses']*(len(e['body'])-1),-len(e['body']),e['name']))
    return dict(cat,index=dict(idx))
def check_entry(entry,m):
    m.pay('catalogue_entry');body=entry['body']
    if entry['name']!=K.digest(body) or not body or body[0]['select'] is not None:raise K.Invalid('macro shape')
    for j,step in enumerate(body):
        m.pay('catalogue_step')
        if set(step)!={'select','signature'}:raise K.Invalid('macro instruction')
        if j:
            a,b=step['select']
            if type(a) is not int or type(b) is not int or not 0<=a<j or b<0:raise K.Invalid('macro address')
def execute_call(g,body,start):
    """Relative-address executable program. Guards can stop after an exact
    prefix; every committed operation is correct regardless of guard.
    The caller may continue constructing a program after any mismatch."""
    boundaries=[];actual=[]
    for j,step in enumerate(body):
        g.m.pay('macro_instruction')
        if j==0:v=start
        else:
            p,k=step['select']
            if p>=len(boundaries) or k>=len(boundaries[p]):break
            v=boundaries[p][k]
        if v not in g.live or g.signature(v)!=step['signature']:break
        boundaries.append(g.eliminate(v));actual.append(v)
    return actual

def synthesize(g,cat):
    if cat.get('schema')!='v186-programs':raise K.Invalid('catalogue schema')
    idx=cat.get('index',{});program=[];calls=[];obligations=[]
    while g.live:
        # All currently live variables enter generic economic search.
        v=min(sorted(g.live),key=g.estimate)
        # A concrete scoped obstruction to the proposed dense contraction,
        # not a claim of mathematical impossibility. Construct an exact
        # representation repair before proceeding. Try all live variables
        # in increasing measured slice cost as resources permit.
        estimate=g.estimate(v)[0];remaining=g.m.cap-g.m.paid
        if estimate>remaining:
            repaired=False
            obligations.append(dict(kind='expensive_contraction',var=v,cartesian_rows=estimate,remaining_paid=remaining))
            def scan_cost(x):
                g.m.pay('repair_candidate')
                return len(g.domains[x])+sum(len(g.factors[f][1]) for f in g.inc[x]),x
            for q in sorted(g.live,key=scan_cost):
                # Charge all attempted repairs. A scan predicted to exceed
                # the remaining budget is itself a scoped unresolved task.
                if scan_cost(q)[0]>g.m.cap-g.m.paid:break
                witness=g.quotient(q)
                if witness is not None:
                    program.append(dict(op='quotient',var=q,witness=witness))
                    obligations.append(dict(kind='repaired_representation',var=q,old=len(witness['mapping']),new=len(witness['sizes'])))
                    repaired=True;break
            if repaired:continue
        sig=g.signature(v);entries=idx.get(K.digest(sig),())
        handled=False
        for entry in entries:
            g.m.pay('macro_candidate');check_entry(entry,g.m)
            out=execute_call(g,entry['body'],v)
            if not out:continue
            program.append(dict(op='call',name=entry['name'],body=entry['body'],start=v,expanded=out))
            calls.append(dict(name=entry['name'],executed=len(out),length=len(entry['body']),complete=len(out)==len(entry['body'])))
            if len(out)!=len(entry['body']):
                obligations.append(dict(kind='macro_guard_mismatch',name=entry['name'],committed_prefix=len(out)))
            handled=True;break
        if not handled:
            g.eliminate(v);program.append(dict(op='eliminate',var=v))
    return program,calls,obligations

def execute(g,program):
    for step in program:
        g.m.pay('proof_instruction')
        if step['op']=='eliminate' and set(step)=={'op','var'}:g.eliminate(step['var'])
        elif step['op']=='quotient' and set(step)=={'op','var','witness'}:
            if g.quotient(step['var'])!=step['witness'] or step['witness'] is None:raise K.Invalid('quotient replay mismatch')
        elif step['op']=='call' and set(step)=={'op','name','body','start','expanded'}:
            if K.digest(step['body'])!=step['name']:raise K.Invalid('macro hash')
            for j,s in enumerate(step['body']):
                if set(s)!={'select','signature'}:raise K.Invalid('macro syntax')
                if j:
                    a,b=s['select']
                    if type(a) is not int or type(b) is not int or not 0<=a<j or b<0:raise K.Invalid('macro address')
                elif s['select'] is not None:raise K.Invalid('macro first address')
            if execute_call(g,step['body'],step['start'])!=step['expanded'] or not step['expanded']:raise K.Invalid('macro expansion')
        else:raise K.Invalid('unknown instruction')
    return g.finish()

def obligation(rep,cap):
    n=rep['candidate_assignments']
    return dict(kind='direct_expansion_work',assignments=n,paid_cap=cap,
                direct_enumeration_exceeds_cap=n>cap,
                scope='encoded Cartesian assignments; not a lower bound on other methods')

def derive(d,cap,deadline,cat):
    m=U.Meter(cap,deadline);g=None;rep=None;stage='compile'
    try:
        g,rep=K.compile_graph(d,m);stage='synthesize'
        pr,calls,obs=synthesize(g,cat);stage='finish';v=g.finish()
        if type(v) not in (int,bool) and not isinstance(v,K.Fraction):raise K.Invalid('non-scalar')
        cert=dict(kind='v186_relation_program',task_digest=M.digest(d),value=R.encode(v),
                  representation=rep,program=pr,trace=g.history,peak=g.peak)
        return dict(status='certified_exact',certificate=cert,answer=E.norm(v),paid=m.paid,counts=dict(m.count),
                    calls=calls,obligations=[obligation(rep,cap),*obs])
    except (U.Stop,U.Unsupported,K.Invalid,ArithmeticError,ValueError,TypeError,KeyError,IndexError,RecursionError) as ex:
        return dict(status='unresolved',reason=str(ex),stage=stage,paid=m.paid,counts=dict(m.count),representation=rep,
                    trace=g.history if g else [],obligations=([obligation(rep,cap)] if rep else [])+
                    [dict(kind='unresolved_continuation',stage=stage,reason=str(ex),remaining_variables=len(g.live) if g else None,
                          remaining_factors=len(g.factors) if g else None)])

def verify(d,cert,cap,deadline):
    if cert['kind']!='v186_relation_program' or cert['task_digest']!=M.digest(d):raise K.Invalid('foreign proof')
    m=U.Meter(cap,deadline);g,rep=K.compile_graph(d,m)
    if rep!=cert['representation']:raise K.Invalid('representation replay mismatch')
    v=execute(g,cert['program'])
    if R.encode(v)!=cert['value'] or g.history!=cert['trace'] or g.peak!=cert['peak']:raise K.Invalid('program replay mismatch')
    return v,m.paid,dict(m.count)

def solve(d,cap=300000,seconds=6,cat=None):
    d=M.normalize(d);start=time.monotonic();deadline=start+seconds
    if d['kind']=='construct':
        r=E.worker(d,'construct-empty',seconds,cap,O.empty())
        return dict(r,task_digest=M.digest(d),chosen='v185-construction',elapsed=time.monotonic()-start)
    if d['kind']!='evaluate':return dict(status='outside',verified=False,task_digest=M.digest(d))
    r=derive(d,cap//2,deadline,cat or empty())
    # A failed representation obligation can be discharged by the checked
    # literal interpreter if the remaining budget suffices. No old solving
    # technique is called; both routes are exact semantics of the same term.
    if r['status']=='unresolved' and r['paid']<cap//2 and r.get('stage')=='compile':
        q=L.derive(d,cap//2-r['paid'],deadline)
        if q['status']=='certified_exact':
            try:
                v,c=L.verify(d,q['certificate'],cap-r['paid']-q['paid'],deadline)
                return dict(q,answer=E.norm(v),verified=True,total_paid=r['paid']+q['paid']+c,
                            chosen='literal',failed_representation=r,task_digest=M.digest(d),elapsed=time.monotonic()-start)
            except (U.Stop,U.Unsupported,K.Invalid,ArithmeticError,ValueError,TypeError,KeyError,IndexError,RecursionError) as ex:
                q.update(status='unresolved',replay_error=str(ex))
        r['literal_attempt']=q;r['paid']+=q['paid']
    r.update(verified=False,total_paid=r['paid'],chosen='program',task_digest=M.digest(d))
    if r['status']=='certified_exact':
        try:
            v,c,counts=verify(d,r['certificate'],cap-r['paid'],deadline)
            r.update(verified=True,replay_paid=c,replay_counts=counts,total_paid=r['paid']+c,answer=E.norm(v))
        except (U.Stop,U.Unsupported,K.Invalid,ArithmeticError,ValueError,TypeError,KeyError,IndexError,RecursionError) as ex:
            r.update(status='unresolved',answer=None,replay_error=str(ex))
    r['elapsed']=time.monotonic()-start;return r

def harvest(cat,cert,origin,cap):
    """Abstract every connected consecutive proof subprogram that fits the
    explicit promotion-work budget. Relative addressing, not stored answers,
    scopes, domain sizes, or task IDs. No fixed length / arity ceiling."""
    entries={e['name']:e for e in cat['entries']};trace=cert['trace'];paid=0;new=0
    for i in range(len(trace)):
        body=[dict(select=None,signature=trace[i]['signature'])];boundaries=[trace[i]['boundary']]
        for j in range(i+1,len(trace)):
            paid+=1
            if paid>cap:return dict(schema='v186-programs',entries=sorted(entries.values(),key=lambda e:e['name'])),dict(paid=cap,new=new,exhausted=True)
            v=trace[j]['var'];addr=None
            for k in range(len(boundaries)-1,-1,-1):
                paid+=1
                if paid>cap:return dict(schema='v186-programs',entries=sorted(entries.values(),key=lambda e:e['name'])),dict(paid=cap,new=new,exhausted=True)
                if v in boundaries[k]:addr=[k,boundaries[k].index(v)];break
            if addr is None:break
            body.append(dict(select=addr,signature=trace[j]['signature']));boundaries.append(trace[j]['boundary'])
            # Charge actual copied program length; stop only at global budget.
            if paid+len(body)>cap:return dict(schema='v186-programs',entries=sorted(entries.values(),key=lambda e:e['name'])),dict(paid=paid,new=new,exhausted=True)
            paid+=len(body);name=K.digest(body)
            if name not in entries:
                entries[name]=dict(name=name,body=list(body),uses=0,origins=[]);new+=1
            e=entries[name];e['uses']+=1
            if origin not in e['origins']:e['origins'].append(origin)
    return dict(schema='v186-programs',entries=sorted(entries.values(),key=lambda e:e['name'])),dict(paid=paid,new=new,exhausted=False)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--cap',type=int,default=300000);ap.add_argument('--seconds',type=float,default=6)
    ap.add_argument('--catalogue');ap.add_argument('--out',required=True)
    a=ap.parse_args()
    import os
    if os.name=='posix':
        import resource
        resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    r=solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else empty());E.dump(a.out,r)
if __name__=='__main__':main()
