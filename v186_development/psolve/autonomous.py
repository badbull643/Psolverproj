"""Statement-only / ordinary term research entry. No answer oracle.
Search mode deliberately excludes V176 supplied composition execution and the
legacy solver. Full mode preserves all old routes with the remaining time.
"""
import math,time,itertools,json,tempfile,multiprocessing as mp,hashlib
from pathlib import Path
from . import terms as T, reasoning as R, projection as P, residual_count as F, program_search as S, integration as V
from .spec import Spec
from .statement import StatementError
class Unsupported(ValueError):pass
def check(deadline):S.check(deadline)
def desc(t,p):return P.descriptor(t,p)
def exact(kind,d,value,**extra):return dict(kind=kind,descriptor=d,value=value,**extra)
def direct(d,deadline):
    t=R.decode(d['term']);p=d['parameters']
    if any(u.op in ('dom_reals','opaque','div') for u in T.walk(t)):raise Unsupported('not exact finite direct')
    if t.op not in T.PROBLEM_KINDS:
        if any(u.op in T.BINDERS or u.op.startswith('dom_') for u in T.walk(t)):raise Unsupported('nested direct value')
        z=T.fast(t)(p)
        if type(z) not in (int,bool):raise Unsupported('not exact scalar')
        return exact('finite_direct',d,z,visits=1)
    if t.op not in ('count','exists','forall','minimum','maximum'):raise Unsupported('not direct kind')
    # Bound ALL nested quantifier expansions before doing any evaluation;
    # admit only static domains in this small exhaustive route.
    def size(u):
        if T.free_vars(u):raise Unsupported('dependent direct quantifier')
        if u.op=='dom_integers':
            lo,hi=[F.static(a,p) for a in u.args];n=hi-lo+1
        elif u.op=='dom_subsets':
            n=size(u.args[0]);k=u.args[1]
            if k.op=='const' and k.args[0] is None:
                if n>15:raise Unsupported('direct subset cap')
                n=2**n
            else:
                k=F.static(k,p);n=math.comb(n,k) if 0<=k<=n else 0
        elif u.op=='dom_tuples':n=math.prod(size(a) for a in u.args)
        elif u.op=='dom_permutations':
            n=size(u.args[0])
            if n>8:raise Unsupported('direct permutation cap')
            n=math.factorial(n)
        elif u.op=='dom_sequences':
            n0=size(u.args[0]);k=F.static(u.args[1],p)
            if not 0<=k<=128 or k*math.log2(max(n0,1))>16:raise Unsupported('direct sequence cap')
            n=n0**k
        elif u.op in ('dom_functions','dom_colourings'):
            a=size(u.args[0]);b=size(u.args[1]) if u.op=='dom_functions' else F.static(u.args[1],p)
            if not 0<=a<=128 or a*math.log2(max(b,1))>16:raise Unsupported('direct function cap')
            n=b**a
        else:raise Unsupported('foreign direct domain')
        if not 0<=n<=50000:raise Unsupported('direct domain cap')
        return n
    visits=1
    for u in T.walk(t):
        if u.op in T.BINDERS:
            n=size(u.args[1]);visits*=max(1,n)
            if visits>50000:raise Unsupported('direct expansion cap')
    check(deadline);z=T.fast(t)(p);check(deadline)
    if type(z) not in (int,bool):raise Unsupported('not exact scalar')
    return exact('finite_direct',d,z,visits=visits)
def modular(d,deadline):
    t=R.decode(d['term']);p=d['parameters']
    if t.op!='count':raise Unsupported('not count')
    q,dom,phi=t.args;name=q.args[0];ds=dom.args if dom.op=='dom_tuples' else (dom,)
    if len(ds)>2 or not all(a.op=='dom_integers' for a in ds):raise Unsupported('not small-dimensional integer range')
    bounds=[tuple(F.static(a,p) for a in u.args) for u in ds];mods=[]
    def polynomial(u):
        if u.op=='const':return type(u.args[0]) is int
        if u.op=='param':return type(p.get(u.args[0])) is int
        if u.op=='var':return len(ds)==1 and dom.op!='dom_tuples' and u.args[0]==name
        if u.op=='index':
            a,i=u.args
            return dom.op=='dom_tuples' and a.op=='var' and a.args[0]==name and i.op=='const' and type(i.args[0]) is int and 0<=i.args[0]<len(ds)
        if u.op in ('add','sub','mul','neg'):return all(polynomial(a) for a in u.args)
        if u.op=='pow':
            try:return polynomial(u.args[0]) and 0<=F.static(u.args[1],p)<=8
            except Exception:return False
        return False
    def scalar(u):
        if u.op=='mod':
            a,b=u.args;m=F.static(b,p)
            if type(m) is not int or not 1<=m<=10000 or not polynomial(a):raise Unsupported('non-polynomial congruence')
            mods.append(m);return
        if u.op in ('const','param') and type(F.static(u,p)) is int:return
        if u.op in ('add','sub','mul','neg','abs'):
            for a in u.args:scalar(a)
            return
        raise Unsupported('unproved periodic expression')
    def pred(u):
        if u.op in ('and','or','not'):
            for a in u.args:pred(a)
        elif u.op in ('eq','ne','le','lt'):
            for a in u.args:scalar(a)
        elif u.op=='const' and type(u.args[0]) is bool:return
        else:raise Unsupported('unproved periodic predicate')
    pred(phi)
    if not mods:raise Unsupported('no modular quotient')
    period=math.lcm(*mods)
    if period**len(ds)>6000000:raise Unsupported('residue table cap')
    multiplicities=[[(hi-r)//period-(lo-1-r)//period for r in range(period)] for lo,hi in bounds]
    if any(lo>hi for lo,hi in bounds):raise Unsupported('empty interval')
    fn=T.fast(phi);env=dict(p);total=0;qualifies=0
    for i,row in enumerate(itertools.product(range(period),repeat=len(ds))):
        if i%4096==0:check(deadline)
        env[name]=row if dom.op=='dom_tuples' else row[0];v=fn(env)
        if type(v) is not bool:raise Unsupported('not Boolean')
        if v:qualifies+=1;total+=math.prod(multiplicities[j][r] for j,r in enumerate(row))
    return exact('proved_residue_quotient',d,total,moduli=mods,period=period,qualifying_residue_tuples=qualifies,visits=period**len(ds))
def clique(d,deadline):
    t,p,name,_,_,cond,g,k=P.inspect(d)
    if t.op!='maximum':raise Unsupported('not cardinality maximum')
    pr=P.projection(d,600000);P.check_projection(pr);check(deadline)
    if not pr['complete']:raise Unsupported('not complete projection')
    if any(e['mask'].bit_count()!=2 for e in pr['conflicts']):
        n=len(g);edges=tuple(e['mask'] for e in pr['conflicts'])
        m=P._greedy(n,edges,8,0);w=frozenset(g[i] for i in range(n) if m>>i&1)
        if not T.fast(cond)(dict(p,**{name:w})):raise ValueError('invalid hypergraph witness')
        lo=len(w);hi=P._upper((1<<n)-1,edges)
        return dict(kind='searched_clique_cover',descriptor=d,projection=pr,method='conflict_packing',trials=[],partition=[],witness=R.encode(w),lower=lo,upper=hi,value=lo if lo==hi else None)
    n=len(g);edges={e['mask'] for e in pr['conflicts']};adj=[{j for j in range(n) if i!=j and (1<<i|1<<j) in edges} for i in range(n)]
    # Construct candidate partitions from relation and order, never a supplied
    # modulus or a problem label; exact checks for every clique/witness.
    orders=[list(range(n)),list(reversed(range(n))),sorted(range(n),key=lambda i:(-len(adj[i]),i)),sorted(range(n),key=lambda i:(len(adj[i]),i))]
    trials=[];best=None;wb=None
    for order in orders:
        check(deadline);groups=[];wit=[]
        for i in order:
            for group in groups:
                if all(j in adj[i] for j in group):group.append(i);break
            else:groups.append([i])
            if not any(j in adj[i] for j in wit):wit.append(i)
        trials.append(dict(order=order,cliques=len(groups),witness=len(wit)))
        if best is None or len(groups)<len(best):best=groups
        if wb is None or len(wit)>len(wb):wb=wit
    # Construct additional exact witness with inherited greedy.
    m=P._greedy(n,tuple(sorted(edges)),8,0);w=[i for i in range(n) if m>>i&1]
    if len(w)>len(wb):wb=w
    if sorted(i for group in best for i in group)!=list(range(n)) or any((1<<i|1<<j) not in edges for group in best for i,j in itertools.combinations(group,2)):raise ValueError('invalid partition')
    witness=frozenset(g[i] for i in wb)
    if not T.fast(cond)(dict(p,**{name:witness})):raise ValueError('invalid literal witness')
    return dict(kind='searched_clique_cover',descriptor=d,projection=pr,trials=trials,partition=best,witness=R.encode(witness),lower=len(wb),upper=len(best),value=len(wb) if len(wb)==len(best) else None)
def nested(d,deadline,depth):
    t=R.decode(d['term']);p=d['parameters']
    if depth>=3 or t.op not in ('minimum','maximum') or t.args[1].op!='dom_integers' or not R.same(t.args[0],t.args[2]) or t.args[-1].op not in ('exists','forall'):raise Unsupported('not ordered recursive objective')
    lo,hi=(F.static(a,p) for a in t.args[1].args)
    if not 0<=hi-lo<128:raise Unsupported('ordered domain cap')
    vals=range(lo,hi+1) if t.op=='minimum' else range(hi,lo-1,-1);children=[]
    for v in vals:
        check(deadline);sub=T.substitute_many(t.args[-1],{t.args[0].args[0]:T.wrap(v)})
        cert,attempts=search(desc(sub,p),deadline,depth+1)
        if cert is None or type(cert.get('value')) is not bool:raise Unsupported('nested obligation unresolved')
        children.append(dict(candidate=v,proof=cert))
        if cert['value']:return exact('ordered_recursive',d,v,children=children)
    raise Unsupported('no feasible candidate')
def search(d,deadline,depth=0,checkpoint=None):
    t=R.decode(d['term']);attempts=[]
    # Complete problem shape chooses eligible grammar families; no names/data
    # except literal syntax. Failed strategies are logged independently.
    funcs=[('direct',direct),('modular',modular)]
    if t.op in ('minimum','maximum') and t.args[-1].op in ('forall','exists'):
        if t.args[1].op=='dom_integers':funcs.append(('nested',lambda d,dl:nested(d,dl,depth)))
        elif t.args[1].op=='dom_subsets':funcs.append(('clique',clique))
    if t.op in ('count','exists','forall','maximum','minimum'):funcs.append(('state_search',S.compose))
    for name,fn in funcs:
        check(deadline);start=time.monotonic()
        try:
            z=fn(d,deadline);attempts.append(dict(route=name,status='constructed',seconds=time.monotonic()-start))
            if z.get('value') is None:
                if checkpoint and z['kind']=='searched_clique_cover':
                    v=verify(z,deadline)
                    checkpoint(z,attempts)
                continue
            return z,attempts
        except (Unsupported,P.Unsupported,F.Unsupported,S.Unsupported,TypeError,ValueError,ArithmeticError,KeyError,AttributeError,IndexError) as e:
            attempts.append(dict(route=name,status='unsupported',reason=repr(e),seconds=time.monotonic()-start))
    return None,attempts
def verify(z,deadline=float('inf')):
    kind=z['kind'];d=z['descriptor']
    if kind=='synthesized_state_program_v1':return S.verify(z,deadline)
    if kind=='ordered_recursive':
        t=R.decode(d['term']);p=d['parameters'];lo,hi=(F.static(a,p) for a in t.args[1].args)
        vals=list(range(lo,z['value']+1) if t.op=='minimum' else range(hi,z['value']-1,-1))
        if t.op not in ('minimum','maximum') or not R.same(t.args[0],t.args[2]) or not lo<=z['value']<=hi or [a['candidate'] for a in z['children']]!=vals:raise ValueError('ordered objective proof')
        for i,row in enumerate(z['children']):
            sub=T.substitute_many(t.args[-1],{t.args[0].args[0]:T.wrap(row['candidate'])})
            if row['proof']['descriptor']!=desc(sub,p) or verify(row['proof'],deadline) is not (i==len(vals)-1):raise ValueError('inner obligation')
        return z['value']
    fn={'finite_direct':direct,'proved_residue_quotient':modular,'searched_clique_cover':clique}[kind]
    if fn(d,deadline)!=z:raise ValueError('literal certificate replay mismatch')
    return z['value']
def _record(cert,attempts,elapsed):
    val=cert.get('value');isexact=val is not None
    lo,hi=(val,val) if isexact else (cert['lower'],cert['upper'])
    return dict(status='checked',route=cert['kind'],certificate=cert,verified=dict(lower=lo,upper=hi,exact=isexact),value=val,attempts=attempts,elapsed=elapsed)
def _worker(path,out,seconds):
    start=time.monotonic();deadline=start+seconds;s=Spec(path);d=desc(s.term,s.params)
    def checkpoint(z,a):V._write(out,_record(z,a,time.monotonic()-start))
    try:
        cert,attempts=search(d,deadline,checkpoint=checkpoint)
        if cert is not None:
            v=verify(cert,deadline)
            if v!=cert['value']:raise ValueError('wrong replay value')
            checkpoint(cert,attempts)
        elif not Path(out).exists():V._write(out,dict(status='not_admitted',attempts=attempts,reason='no checked composition'))
    except Exception as e:
        if not Path(out).exists():V._write(out,dict(status='timeout' if isinstance(e,TimeoutError) else 'failed',reason=repr(e)))
def bounded(path,seconds):
    if seconds<=.02:return dict(status='not_attempted',reason='insufficient search budget')
    with tempfile.TemporaryDirectory(prefix='v177-') as tmp:
        out=Path(tmp)/'cert.json';proc=mp.get_context('fork').Process(target=_worker,args=(path,out,seconds));started=time.monotonic()
        proc.start();proc.join(max(0,seconds-(time.monotonic()-started)));killed=proc.is_alive()
        if killed:proc.kill();proc.join()
        result=json.loads(out.read_text()) if out.exists() else dict(status='timeout' if killed else 'failed',reason='search worker ended without checked evidence')
        result['worker_elapsed']=time.monotonic()-started;result['worker_killed']=killed;proc.close();return result
def solve(path,budget,library_path,seed,legacy,mode='full'):
    start=time.monotonic();istext=Path(path).suffix.lower() in ('.txt','.md')
    try:s=Spec(path)
    except StatementError as e:
        return dict(problem=Path(path).stem,input_kind='statement',interpretation='rejected',parse_error=str(e),evidence_status='no_result',answer=None,budget=budget,mode=mode,source_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),elapsed_seconds=time.monotonic()-start),'STATEMENT REJECTED: '+str(e)
    from . import general_integration as G
    meta=dict(input_kind='statement' if istext else 'formal_encoding',interpretation='parsed' if istext else 'provided',literal=R.encode(s.term) if s.term is not None else None,mode=mode,source_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())
    if s.term is None or s.outside:
        if mode=='search':return dict(**meta,answer=None,evidence_status='no_result',reason='no literal term'),'NO RESULT'
        r,trace=G.solve(path,budget,library_path,seed,legacy);r.update(meta);return r,trace
    n=bounded(path,max(0,budget*(.96 if mode=='search' else .72)-(time.monotonic()-start)))
    checked=n.get('status')=='checked';closed=checked and n['verified']['exact']
    remain=max(0,budget-(time.monotonic()-start))
    if closed or mode=='search' or remain<.1:
        old=dict(problem=s.name,kind=s.kind,params=s.params,answer=None,strength=None,stages={})
        r=V.arbitrate(old,n);trace='V177 searched program: '+str(n.get('route',n.get('reason')))
        if library_path and not Path(library_path).exists():Path(library_path).write_text('[]')
    else:
        r,trace=G.solve(path,remain,library_path,seed,legacy)
        if checked:
            oldn=r.get('native_route',{});vv=n['verified']
            if oldn.get('status')=='checked':
                oldv=oldn['verified'];lo=max(vv['lower'],oldv['lower']);hi=min(vv['upper'],oldv['upper'])
                if lo>hi:raise ValueError('checked evidence disagrees')
                r.update(interval=[lo,hi],candidate=lo,answer=lo if lo==hi else None,evidence_status='certified_exact' if lo==hi else 'certified_interval',strength='certified-exact' if lo==hi else 'certified-interval')
            else:
                r=V.arbitrate(r,n)
    if closed:r.update(answer=n['value'],candidate=None,interval=None,evidence_status='certified_exact',strength='certified-exact',how='replayed '+n['route'])
    r.update(meta,search_route=n,budget=budget,elapsed_seconds=time.monotonic()-start)
    trace='V177 input '+meta['input_kind']+'; mode '+mode+'\n'+trace+'\nFINAL: '+r['evidence_status']+' '+str(r.get('answer'))
    return r,trace
