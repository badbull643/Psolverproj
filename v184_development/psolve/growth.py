"""V178: verified, append-only grammar of abstract typed constructions.

No discipline labels. Elementary action semantics use the inherited term
language. A named expression is a definition, not a theorem about unseen
inputs. Every invocation expands to old terms, with a fresh contract check.
The finite expression synthesizer and its type rules are supplied; the
operation bodies discovered during search are not.
"""
import collections,hashlib,itertools,json,math,os,time
from pathlib import Path
from . import terms as T, reasoning as R, obligations as O, synthesis as Y, procedures as V
TYPE=('int','bool','pair')
PRIMITIVES={
 'add':(('int','int'),'int'), 'sub':(('int','int'),'int'), 'mul':(('int','int'),'int'), 'neg':(('int',),'int'),
 'lt':(('int','int'),'bool'), 'le':(('int','int'),'bool'), 'eq_i':(('int','int'),'bool'),
 'eq_b':(('bool','bool'),'bool'), 'not':(('bool',),'bool'), 'and':(('bool','bool'),'bool'), 'or':(('bool','bool'),'bool'),
 'if_i':(('bool','int','int'),'int'), 'if_b':(('bool','bool','bool'),'bool'),
 'pair':(('int','int'),'pair'), 'first':(('pair',),'int'), 'second':(('pair',),'int'),
}
COMMUTATIVE={'add','mul','eq_i','eq_b','and','or'}
# Explicit resource limits. These are research limits, not mathematical axioms.
MAX_ENTRIES=24;MAX_PROOFS=16;MAX_ROWS=216;MAX_ARGS=4;MAX_BODY=256;MAX_EXPANSION=4096
class Invalid(ValueError):pass
class SearchStop(Exception):pass
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def decode_data(x):
    if type(x) is list:return tuple(decode_data(v) for v in x)
    return x
def typed(v,t):
    return (type(v) is int if t=='int' else type(v) is bool if t=='bool' else type(v) is tuple and len(v)==2 and all(type(i) is int for i in v) if t=='pair' else False)
def count_nodes(e):
    if e[0] in ('arg','const'):return 1
    return 1+sum(count_nodes(x) for x in e[2:])
def cost(e):
    if e[0] in ('arg','const'):return 0
    return 1+sum(cost(x) for x in e[2:])
def check_time(deadline):
    if time.monotonic()>=deadline:raise SearchStop('wall deadline')
def primitives_term(name,args):
    if name in ('eq_i','eq_b'):return T.Node('eq',*args)
    if name in ('if_i','if_b'):return T.if_(*args)
    if name=='pair':return T.Node('tuple',*args)
    if name=='first':return args[0][0]
    if name=='second':return args[0][1]
    return T.Node(name,*args)
def infer(e,types,defs):
    if type(e) is not tuple or len(e)<2:raise Invalid('malformed expression')
    kind,v,*args=e
    if kind=='arg':
        if args or type(v) is not int or not 0<=v<len(types):raise Invalid('unlinked argument')
        return types[v]
    if kind=='const':
        if len(args)!=1 or v not in TYPE or not typed(args[0],v):raise Invalid('bad typed literal')
        return v
    if kind=='op':
        if v not in PRIMITIVES:raise Invalid('unknown operation')
        ins,out=PRIMITIVES[v]
    elif kind=='call':
        if v not in defs:raise Invalid('unknown or forward definition')
        a=defs[v];ins,out=tuple(a['inputs']),a['output']
    else:raise Invalid('unknown expression tag')
    if tuple(infer(a,types,defs) for a in args)!=ins:raise Invalid('operand type mismatch')
    return out
def expanded(e,defs):
    if e[0] in ('arg','const'):return e
    args=tuple(expanded(x,defs) for x in e[2:])
    if e[0]=='op':return ('op',e[1],*args)
    def plug(u):
        if u[0]=='arg':return args[u[1]]
        if u[0]=='const':return u
        return (u[0],u[1],*(plug(a) for a in u[2:]))
    z=expanded(plug(decode_data(defs[e[1]]['body'])),defs)
    if count_nodes(z)>MAX_EXPANSION:raise Invalid('expanded definition cap')
    return z
def as_term(e,arguments):
    if e[0]=='arg':return arguments[e[1]]
    if e[0]=='const':return T.wrap(e[2])
    if e[0]!='op':raise Invalid('unexpanded call')
    return primitives_term(e[1],tuple(as_term(x,arguments) for x in e[2:]))
def body_identity(inputs,output,e):return dict(inputs=list(inputs),output=output,body=e)
def name_of(inputs,output,e):return 'object_'+digest(body_identity(inputs,output,e))[:24]
def proof_name(p):return p.name
def empty():return dict(kind='verified_grammar_v178',entries=[])
def load_catalogue(path):
    data=json.loads(Path(path).read_text()) if path and Path(path).exists() else empty()
    validate_catalogue(data);return data
def validate_catalogue(data):
    if type(data) is not dict or set(data)!={'kind','entries'} or data['kind']!='verified_grammar_v178' or type(data['entries']) is not list or len(data['entries'])>MAX_ENTRIES+MAX_PROOFS:raise Invalid('catalogue schema/cap')
    defs={};proofs={}
    for item in data['entries']:
        kind=item.get('kind')
        if kind=='expression':
            if set(item)!={'kind','name','inputs','output','body','expansion','provenance'}:raise Invalid('definition schema')
            ins=tuple(item['inputs']);out=item['output'];b=decode_data(item['body'])
            if not 1<=len(ins)<=MAX_ARGS or any(i not in TYPE for i in ins) or out not in TYPE or count_nodes(b)>MAX_BODY:raise Invalid('definition interface')
            if infer(b,ins,defs)!=out or name_of(ins,out,b)!=item['name'] or item['name'] in defs:raise Invalid('definition identity or type')
            flat=expanded(b,defs)
            if flat!=decode_data(item['expansion']) or infer(flat,ins,{})!=out or count_nodes(flat)>MAX_EXPANSION:raise Invalid('foreign expansion')
            # Meaning is its exact primitive expansion, valid for all typed
            # inputs. Source contract is independently checked on promotion.
            defs[item['name']]=item
        elif kind=='procedure':
            if set(item)!={'kind','name','procedure','source_program','source_binding'}:raise Invalid('procedure schema')
            p=V.Procedure.from_core(item['procedure']);source=O.Program.from_data(item['source_program']);source.run()
            if p.name!=item['name'] or p.name in proofs:raise Invalid('procedure identity')
            steps,outputs,facts=p.expand(source.obligation,tuple(item['source_binding']))
            if len(outputs)!=1 or not R.same(facts[outputs[0]],source.run()):raise Invalid('procedure source replay')
            proofs[p.name]=p
        else:raise Invalid('foreign catalogue entry')
    if len(defs)>MAX_ENTRIES or len(proofs)>MAX_PROOFS:raise Invalid('entry cap')
    return defs,proofs
def save_catalogue(path,data):
    if path:
        p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp')
        tmp.write_text(json.dumps(data,indent=1,sort_keys=True));os.replace(tmp,p)
def rows_of(task):
    inputs=task['inputs']
    if type(inputs) is not list or not 1<=len(inputs)<=MAX_ARGS:raise Invalid('input interface')
    types=[];data=[]
    for i,v in enumerate(inputs):
        if set(v)!={'type','values'} or v['type'] not in TYPE or not v['values']:raise Invalid('input type/domain')
        values=tuple(decode_data(x) for x in v['values'])
        if not all(typed(x,v['type']) for x in values) or len(set(values))!=len(values):raise Invalid('invalid input values')
        types.append(v['type']);data.append(values)
    n=math.prod(map(len,data))
    if n>MAX_ROWS:raise Invalid('input exhaustivity cap')
    return tuple(types),tuple(itertools.product(*data))
def finite_bool(term,allowed):
    # No opaque callbacks, undisclosed variables or executable Python.
    if T.free_vars(term)-set(allowed) or any(u.op=='param' for u in T.walk(term)):raise Invalid('foreign predicate variables')
    ops={'const','var','add','sub','mul','neg','abs','lt','le','eq','ne','and','or','not','if','index','tuple','pow','mod','floordiv'}
    if any(u.op not in ops for u in T.walk(term)):raise Invalid('unsupported contract predicate')
    return T.fast(term)
def env_of(row):return {'x'+str(i):v for i,v in enumerate(row)}
def make_check(task,types,rows):
    kind=task['kind'];out=task.get('output')
    if kind=='design':
        if out not in TYPE:raise Invalid('output type')
        fn=finite_bool(R.decode(task['condition']),tuple('x'+str(i) for i in range(len(types)))+('result',))
        # Evaluate the actual contract, not an expected value vector.
        envs=[env_of(row) for row in rows]
        def accepts(vals):
            for env,v in zip(envs,vals):
                r=fn(dict(env,result=v))
                if type(r) is not bool:raise Invalid('non-Boolean contract')
                if not r:return False
            return True
        return out,accepts,None
    if kind=='cut':
        if out!='bool':raise Invalid('cut output must be Boolean')
        names=['x'+str(i) for i in range(len(types))]
        fs=[finite_bool(R.decode(task[k]),names) for k in ('antecedent','alternative','conclusion')]
        observations=tuple(tuple(f(env_of(row)) for row in rows) for f in fs)
        if not all(type(v) is bool for column in observations for v in column):raise Invalid('nonboolean cut')
        a,b,c=observations
        def accepts(vals):
            # Both obligations must hold. Also require strict intermediate
            # information: A proper subset L proper subset C on this grid.
            return (all(not x or y for x,y in zip(a,vals)) and
                    all(not (y or z) or w for y,z,w in zip(vals,b,c)) and
                    any(y and not x for x,y in zip(a,vals)) and any(w and not y for y,w in zip(vals,c)))
        return out,accepts,observations
    raise Invalid('unknown contract kind')
def vector_op(op,vs):
    if op in ('eq_i','eq_b'):fn=T.ARITH['eq']
    elif op in T.ARITH:fn=T.ARITH[op]
    elif op=='neg':fn=lambda a:-a
    elif op=='not':fn=lambda a:not a
    elif op=='and':fn=lambda a,b:a and b
    elif op=='or':fn=lambda a,b:a or b
    elif op in ('if_i','if_b'):fn=lambda p,a,b:a if p else b
    elif op=='pair':fn=lambda a,b:(a,b)
    elif op=='first':fn=lambda a:a[0]
    elif op=='second':fn=lambda a:a[1]
    else:raise Invalid('unknown operator')
    return tuple(fn(*v) for v in zip(*vs))
def vector_eval(e,vs,n):
    if e[0]=='arg':return vs[e[1]]
    if e[0]=='const':return (e[2],)*n
    return vector_op(e[1],tuple(vector_eval(a,vs,n) for a in e[2:]))
def comps(n,k):
    if k==0:
        if n==0:yield ()
    elif k==1:yield (n,)
    else:
        for i in range(n+1):
            for x in comps(n-i,k-1):yield (i,*x)
def search_expression(task,active,deadline,trial_cap=30000,max_cost=5):
    types,rows=rows_of(task);out,accepts,obs=make_check(task,types,rows)
    allowed=task.get('allowed_inputs',list(range(len(types))))
    if type(allowed) is not list or not allowed or len(set(allowed))!=len(allowed) or any(type(i) is not int or not 0<=i<len(types) for i in allowed):raise Invalid('allowed input interface')
    reg=collections.defaultdict(list);seen={k:set() for k in TYPE};attempts=0;states=0;calls=0;reasons=[];hit=None;current=0;per_cost=collections.Counter()
    def add(t,e,v,k):
        nonlocal attempts,states,hit
        if attempts>=trial_cap:raise SearchStop('candidate cap')
        attempts+=1;per_cost[k]+=1
        if attempts%128==0:check_time(deadline)
        if v in seen[t]:return
        seen[t].add(v);reg[t,k].append((e,v));states+=1
        if t==out and accepts(v):hit=e;raise SearchStop('found')
    try:
        for i in allowed:add(types[i],('arg',i),tuple(row[i] for row in rows),0)
        for t,v in [('int',0),('int',1),('int',-1),('bool',False),('bool',True)]:add(t,('const',t,v),(v,)*len(rows),0)
        # Named constructions enlarge the actual typed production set, not
        # only the output catalogue. Cost is one production; separately
        # record expanded elementary cost in the certificate.
        rules=[('call',k,tuple(v['inputs']),v['output']) for k,v in active.items()]+[('op',k,*v) for k,v in PRIMITIVES.items()]
        flat={k:decode_data(v['expansion']) for k,v in active.items()}
        for current in range(1,max_cost+1):
            check_time(deadline)
            for kind,name,ins,t in rules:
                for ks in comps(current-1,len(ins)):
                    lists=[reg[ty,k] for ty,k in zip(ins,ks)]
                    if any(not a for a in lists):continue
                    for args in itertools.product(*lists):
                        es=tuple(a[0] for a in args);vs=tuple(a[1] for a in args)
                        if kind=='op' and name in COMMUTATIVE and canon(es[0])>canon(es[1]):continue
                        if kind=='call':
                            calls+=1;vals=vector_eval(flat[name],vs,len(rows))
                        else:vals=vector_op(name,vs)
                        add(t,(kind,name,*es),vals,current)
        reasons.append('cost limit')
    except SearchStop as e:reasons.append(str(e))
    stats=dict(trials=attempts,registers=states,call_trials=calls,production_count=len(PRIMITIVES)+len(active),depth=current,per_cost=dict(per_cost),reason=reasons[-1])
    if hit is None:return None,stats
    flat=expanded(hit,active)
    if infer(hit,types,active)!=out or infer(flat,types,{})!=out:raise Invalid('program type')
    cert=dict(kind='finite_construction_v178',task_digest=digest(task),task=task,program=hit,expansion=flat,
      grammar_cost=cost(hit),elementary_cost=cost(flat),definitions=list(active.values()),rows=len(rows),
      used_names=sorted({u[1] for u in walk_expr(hit) if u[0]=='call'}))
    verify_expression(cert)
    return cert,stats
def verify_expression(cert):
    if cert['kind']!='finite_construction_v178' or digest(cert['task'])!=cert['task_digest']:raise Invalid('certificate task binding')
    task=cert['task'];types,rows=rows_of(task);out,accepts,obs=make_check(task,types,rows)
    d,_=validate_catalogue(dict(kind='verified_grammar_v178',entries=cert['definitions']))
    p=decode_data(cert['program']);flat=expanded(p,d)
    if flat!=decode_data(cert['expansion']) or infer(p,types,d)!=out or infer(flat,types,{})!=out:raise Invalid('certificate expansion or type')
    if any(u[0]=='arg' and u[1] not in task.get('allowed_inputs',list(range(len(types)))) for u in walk_expr(flat)):raise Invalid('forbidden interface read')
    if cert['used_names']!=sorted({u[1] for u in walk_expr(p) if u[0]=='call'}):raise Invalid('named invocation accounting')
    if cert['rows']!=len(rows) or cert['grammar_cost']!=cost(p) or cert['elementary_cost']!=cost(flat):raise Invalid('certificate accounting')
    fn=T.fast(as_term(flat,tuple(T.var('x'+str(i)) for i in range(len(types)))))
    vals=tuple(fn(env_of(r)) for r in rows)
    if not all(typed(v,out) for v in vals) or not accepts(vals):raise Invalid('contract replay failed')
    if task['kind']=='cut':
        a,b,c=obs
        return dict(rows=len(rows),antecedent_implies_intermediate=all(not x or y for x,y in zip(a,vals)),intermediate_or_alternative_implies_conclusion=all(not (y or z) or w for y,z,w in zip(vals,b,c)),strict_extension=any(y and not x for x,y in zip(a,vals)),strict_restriction=any(w and not y for y,w in zip(vals,c)))
    return dict(rows=len(rows),contract_verified=True)
def walk_expr(e):
    yield e
    if e[0] not in ('arg','const'):
        for a in e[2:]:yield from walk_expr(a)
def promote_expression(cert,data):
    # Canonical abstraction of used free input positions, and recursively
    # discovered subexpressions. No task name, target formula or answer enters
    # the definition identity. Existing calls remain explicit dependency links.
    proof=verify_expression(cert);defs,_=validate_catalogue(data);types,_=rows_of(cert['task']);p=decode_data(cert['program']);new=[]
    for u in walk_expr(p):
        if cost(u)<2 or len(defs)>=MAX_ENTRIES:continue
        used=list(dict.fromkeys(v[1] for v in walk_expr(u) if v[0]=='arg'))
        if not 1<=len(used)<=MAX_ARGS:continue
        def abstract(e):
            if e[0]=='arg':return ('arg',used.index(e[1]))
            if e[0]=='const':return e
            return (e[0],e[1],*(abstract(a) for a in e[2:]))
        b=abstract(u);ins=tuple(types[i] for i in used);out=infer(b,ins,defs)
        if count_nodes(b)>MAX_BODY:continue
        try:flat=expanded(b,defs)
        except Invalid:continue
        key=name_of(ins,out,b)
        # Reject identical normalized primitive expansions already named.
        if key in defs or any(tuple(x['inputs'])==ins and x['output']==out and decode_data(x['expansion'])==flat for x in defs.values()):continue
        e=dict(kind='expression',name=key,inputs=list(ins),output=out,body=b,expansion=flat,provenance=cert['task_digest'])
        data['entries'].append(e);defs[key]=e;new.append(key)
    validate_catalogue(data);return new
def proof_search(task,proofs,deadline):
    goal=Y.Goal.from_data(task['goal'])
    g=Y.Grammar(procedures=tuple(proofs.values()))
    r=Y.synthesize(goal,{},g,max_depth=task.get('max_depth',3),max_states=task.get('max_states',4096),seconds=max(0,deadline-time.monotonic()))
    cert=None
    if r.program is not None:
        if not R.same(r.program.run(),goal.target):raise Invalid('proof target mismatch')
        cert=dict(kind='replayed_procedure_v178',task=task,task_digest=digest(task),proof=r.program.to_data(),path=R.encode(r.path),active_procedures=[p.core() for p in proofs.values()],used_names=sorted({a[0] for a in r.path if a[0] in proofs}))
    return cert,dict(status=r.status,stats=r.stats,reason=r.reason,production_count=len(g.rules)+len(proofs))
def verify_proof(cert):
    if cert['kind']!='replayed_procedure_v178' or digest(cert['task'])!=cert['task_digest']:raise Invalid('proof task binding')
    g=Y.Goal.from_data(cert['task']['goal']);p=O.Program.from_data(cert['proof'])
    if p.obligation.to_data()!=g.context.to_data() or not R.same(p.run(),g.target):raise Invalid('proof replay mismatch')
    procs=tuple(V.Procedure.from_core(c) for c in cert['active_procedures']);path=R.decode(cert['path'])
    names={x.name for x in procs}
    if cert['used_names']!=sorted({a[0] for a in path if a[0] in names}) or len(path)>cert['task'].get('max_depth',3):raise Invalid('procedure invocation accounting')
    state=Y.replay_path(g.context,path,Y.goal_grammar(g,Y.Grammar(procedures=procs)))
    if Y.result_for(g,state,{}) is None:raise Invalid('procedure path does not derive target')
    return dict(kernel_steps=len(p.steps),search_steps=len(path),proof_verified=True)
def promote_proof(cert,data):
    verify_proof(cert);_,proofs=validate_catalogue(data)
    p=O.Program.from_data(cert['proof']);proc,idx=V.from_program(p);proc,_=V.optimize(proc)
    if len(proc.code)<2 or len(proofs)>=MAX_PROOFS or proc.name in proofs:return []
    # Existing procedure abstraction plus exact replay at source AND at every
    # subsequent use in the inherited proof-program synthesis engine.
    item=dict(kind='procedure',name=proc.name,procedure=proc.core(),source_program=p.to_data(),source_binding=list(idx))
    data['entries'].append(item);validate_catalogue(data);return [proc.name]
def solve_contract(path,budget,mode,catalogue_path,trial_cap=30000,max_cost=5):
    if mode not in ('fixed','name','grow','cut'):raise Invalid('grammar mode')
    start=time.monotonic();deadline=start+budget
    task=json.loads(Path(path).read_text());data=load_catalogue(catalogue_path);before=digest(data);defs,proofs=validate_catalogue(data)
    active=defs if mode in ('grow','cut') else {};active_proofs=proofs if mode in ('grow','cut') else {}
    cert=None;new=[];stats={};verification=None
    if task['kind']=='cut' and mode=='grow':stats=dict(reason='cut constructor withheld by experimental configuration')
    elif task['kind'] in ('design','cut'):
        cert,stats=search_expression(task,active,deadline,trial_cap,max_cost)
        if cert:
            verification=verify_expression(cert)
            if mode!='fixed':new=promote_expression(cert,data)
    elif task['kind']=='proof':
        cert,stats=proof_search(task,active_proofs,deadline)
        if cert:
            verification=verify_proof(cert)
            if mode!='fixed':new=promote_proof(cert,data)
    else:raise Invalid('foreign contract')
    if mode!='fixed':save_catalogue(catalogue_path,data)
    result=dict(kind='grammar_experiment_v178',input_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),task_digest=digest(task),
                grammar_mode=mode,status='certified' if cert else 'unresolved',certificate=cert,verification=verification,stats=stats,
                before_catalogue=before,after_catalogue=digest(data),active_definitions=list(active),active_procedures=list(active_proofs),new_definitions=new,
                elapsed_seconds=time.monotonic()-start,budget=budget,trial_cap=trial_cap,max_cost=max_cost)
    return result,'V178 grammar '+mode+' '+task['kind']+' '+result['status']+'; named '+str(len(new))
