"""Audit independent exact source oracle, callable semantics, all observed
bindings and construction states, original nested proof replay and lineage."""
import collections,hashlib,json,sys,itertools
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
from dataclasses import dataclass
from psolve import hypersection_discovery as H, adaptive_collection as AC, collection_discovery as CD, relational_discovery as D, universal_discovery as U
from psolve import base_objects as O,base_engine as B,reasoning as R,scoped_proof as C,proof_rules as Q
from cp70_draw import solve_oracle
P=Path(sys.argv[1]);read=lambda n:json.loads((P/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(x):return U.canon(x)
def tup(x):return U.tupleize(x)
def decode(xs):return tuple(R.decode(x) for x in xs)
def rows(g):return tuple((decode(q['context']),tuple(decode(z) for z in q['rows'])) for q in g)
freeze=read('freeze.json');draw=read('draw.json')
assert sha(P/'freeze.json')==draw['freeze'] and sha(P/'input.json')==draw['input'] and sha(P/'oracle.json')==draw['oracle']
assert sha(P/'prior.json')==draw['prior']==freeze['prior']
for n,h in freeze['candidate'].items():assert sha(P/'source'/n)==h,n
for n,h in freeze['baseline'].items():assert sha(P.parent/'cp69_experiment'/'source'/n)==h,n
for n,h in freeze['engineering'].items():assert sha(P/'engineering'/n)==h,n
assert sha(P/'cp70.json')==sha(P/'cp70_reproduced.json')
prevpath=P.parent/'cp69_experiment'/'cp69.json';assert sha(prevpath)==freeze['prior_source_result']
prev=json.loads(prevpath.read_text());prior=read('prior.json')
expected=prev['training_book'];expected['methods'].update(prev['method_training_book']['methods']);assert prior==expected
tasks={q['id']:q for q in read('input.json')};oracle={q['id']:q for q in read('oracle.json')};counts=collections.Counter()
def source(q):
    g=q['mission']['term'];names=[];domains=[]
    while g[1]=='exists':
        v,d,g=g[2];names.append(v[2][0][1]);domains.append(tuple(z[2][0][1] for z in d[2]))
    return names,domains,g
for k,q in tasks.items():
    names,ds,body=source(q);assert all(d==ds[0] for d in ds)
    ws=solve_oracle(body,names,*ds[0]);assert ws==oracle[k]['witnesses'] and bool(ws)==oracle[k]['truth']
def root(r):
    assert r['paid']==sum(r['ledger'].values()) and r['paid']<=r['cap']
    if r['status']!='certified':return None
    m=U.Meter(100000000);a=O.Arena(m);q=B.mission_task(a,tasks[r['record']]['mission'])
    t=C.task(a,B.freeze_params(a,q.args[0],a.value(q.args[1])));p=a.unpack(r['proof']);assert t is a.unpack(r['task'])
    assert C.replay(a,m,t,p);vals=[]
    for _ in range(oracle[r['record']]['arity']):
        rule,pl,ch=C.proof_parts(a,t,p);assert rule.atom=='exists-intro'
        vals.append(Q.literal(a,pl.args[0]));t=C.checked_premises(a,m,t,rule.atom,pl.args)[1];p=ch.args[1]
    assert vals in oracle[r['record']]['witnesses'] and tuple(vals)==decode(r['winner']['values'])
    counts['root_proofs']+=1;return tuple(vals)
def free(p):
    if p[0]=='arg':return {p[1]}
    if p[0] in ('lambda','literal','named'):return set()
    return set().union(*(free(q) for q in p[1:] if isinstance(q,tuple)))
def sub(p,rs):
    if p[0]=='arg':return rs[p[1]]
    if p[0] in ('lambda','literal','named'):return p
    return (p[0],*(sub(q,rs) if isinstance(q,tuple) else q for q in p[1:]))
def nodes(p):
    yield p
    if p[0]=='apply':
        for q in p[2:]:yield from nodes(q)
def source_graph(q):
    names,ds,body=source(q);vertices=[];edges=[]
    def compile(p,path):
        op=p[1];xs=p[2]
        if op=='var':z=D.arg(names.index(xs[0][1]))
        elif op=='const':z=D.literal(xs[0][1])
        else:z=( 'apply',op,*(compile(v,(*path,i)) for i,v in enumerate(xs)))
        vertices.append((path,tuple(sorted(free(z))),z));return z
    def visit(p,path):
        if p[1]=='and':
            for i,v in enumerate(p[2]):visit(v,(*path,i))
        else:
            assert p[1]=='eq';edges.append(H.Edge(path,tuple(compile(v,(*path,i)) for i,v in enumerate(p[2]))))
    visit(body,());n=len(names)
    return H.State(tuple(range(n)),tuple(edges),tuple(D.arg(i) for i in range(n))),dict(arity=n,vertices=vertices,edges=[dict(path=e.key,sides=e.sides,support=tuple(sorted(set().union(*(free(p) for p in e.sides))))) for e in edges]),ds
@dataclass(frozen=True)
class Fn:
    n:int
    p:tuple
    prefix:tuple=()
def op(h,a,b):
    if h=='add':v=a+b
    elif h=='sub':v=a-b
    elif h=='mul':v=a*b
    elif h=='div':v=F(a)/F(b)
    else:raise AssertionError(h)
    return int(v) if isinstance(v,F) and v.denominator==1 else v
class Exact:
    """Independent immutable closure semantics and exact Fraction arithmetic,
    not CP70 VM. Memo only exact replay values."""
    def __init__(self,defs,rd,td):
        self.defs=defs;self.rd=rd;self.td=td
        self.eval=lru_cache(maxsize=100000)(self._eval)
        self.scalar=lru_cache(maxsize=100000)(self._scalar)
    def invoke(self,f,args):
        assert isinstance(f,Fn) and len(f.prefix)+len(args)==f.n
        return self.eval(f.p,(*f.prefix,*args))
    def _eval(self,p,args):
        h,*xs=p
        if h=='arg':return args[xs[0]]
        if h=='literal':return R.decode(list(xs[0]))
        if h=='named':
            d=self.defs[xs[0]];return Fn(d['arity'],d['program'])
        if h=='lambda':return Fn(xs[0],xs[1])
        if h=='tuple':return tuple(self.eval(q,args) for q in xs)
        if h=='get':return self.eval(xs[0],args)[xs[1]]
        if h=='bind':
            f=self.eval(xs[0],args);assert isinstance(f,Fn);return Fn(f.n,f.p,(*f.prefix,*(self.eval(q,args) for q in xs[1:])))
        if h=='invoke':return self.invoke(self.eval(xs[0],args),tuple(self.eval(q,args) for q in xs[1:]))
        if h=='apply':return op(xs[0],*(self.eval(q,args) for q in xs[1:]))
        raise AssertionError(h)
    def _scalar(self,p,row):
        h,*xs=p
        if h=='arg':return row[xs[0]]
        if h=='apply':return op(xs[0],*(self.scalar(q,row) for q in xs[1:]))
        if h=='invoke':return self.eval(self.rd[xs[0][1]]['program'],tuple(self.scalar(q,row) for q in xs[1:]))
        if h=='project':return self.scalar(self.td[xs[0]]['scalar'],tuple(self.scalar(q,row) for q in xs[1:]))
        raise AssertionError(h)
    def clear(self):self.eval.cache_clear();self.scalar.cache_clear()
def graph_ports(s,paths,focus):
    es=[next(e for e in s.edges if e.key==p) for p in paths]
    support=tuple(sorted(set().union(*(free(p) for e in es for p in e.sides))))
    assert focus in support;order=tuple(i for i in support if i!=focus)+(focus,)
    def reindex(p):
        if p[0]=='arg':return D.arg(order.index(p[1]))
        if p[0] in ('lambda','literal','named'):return p
        return tuple(reindex(q) if isinstance(q,tuple) else q for q in p)
    ps=[reindex(p) for e in es for p in e.sides];seen=set(ps)
    for e in es:
        for p in e.sides:
            for q in nodes(p):
                z=reindex(q)
                if z not in seen:seen.add(z);ps.append(z)
    return order,tuple(ps)
def state_wire(z):
    return H.State(tuple(z['active']),tuple(H.Edge(tup(e['path']),tup(e['sides'])) for e in z['edges']),tup(z['restore']),tuple(z['chain']))
def check_state(z,e):
    assert H.state_key(z)==e['state'] and canon(H.state_evidence(z))==canon(e['data'])
def audit(r,b):
    w=root(r);old=set(b.sections)|set(b.crosses);old_s=set(b.sections);old_c=set(b.crosses)
    initial,ev,domains=source_graph(tasks[r['record']]);states={};observed={};bindings={}
    ds=b.defs();exact=Exact(ds,b.prior.rd.defs,b.prior.defs)
    def key(o,cross):
        paths=tup(o['edges']) if cross else (tup(o['edge']),)
        return o['state'],paths,o['focus']
    def verify_obs(e,cross):
        s=states[e['state']];k=key(e,cross);order,ports=graph_ports(s,k[1],e['focus'])
        assert order==tuple(e['order']) and ports==tup(e['ports'])
        gs=rows(e['groups']);assert len(gs)==(1 if len(order)==1 else len(order)+1)
        assert len({ctx for ctx,_ in gs})==len(gs)
        for ctx,rs in gs:
            assert len(ctx)==len(order)-1 and len(rs)==7 and len({z[0] for z in rs})==7
            for x,*vs in rs:
                assert tuple(exact.eval(p,(*ctx,x)) for p in ports)==tuple(vs)
                counts['source_port_observations']+=len(ports)
        observed[k]=(order,ports,gs)
    def validate(d,o,cross):
        k=key(o,cross);order,ports,gs=observed[k]
        assert o['problem']==r['record'] and tuple(o['order'])==order and rows(o['groups'])==gs
        ids=tuple(o['indices']);first=4 if cross else 2
        assert ids[:first]==tuple(range(first)) and len(set(ids))==len(ids)==d['ports']
        assert all(0<=i<len(ports) for i in ids)
        chosen=tuple(ports[i] for i in ids);assert chosen==tup(o['ports'])
        raw=tuple(tuple(z[1:][i] for i in ids) for _,rs in gs for z in rs);n=len(raw)
        diag=[]
        for row in raw:
            if cross:
                diag.extend((a,a,c,c,*row[4:]) for a,c in itertools.product(row[:2],row[2:4]))
            else:diag.extend((a,a,*row[2:]) for a in row[:2])
        v=tuple(exact.scalar(d['scalar'],z) for z in (*diag,*raw));target=R.decode(o['target']);out=v[len(diag):]
        assert all(z==target for z in v[:len(diag)]) and out==decode(o['outputs'])
        assert target==R.decode(d['target']);counts['counterfactual_checks']+=len(v)
        fns=tuple(Fn(len(order),p) for p in chosen);offset=0;predictions=[];outctx=[]
        for ctx,rs in gs:
            vv=out[offset:offset+len(rs)];offset+=len(rs)
            fn=exact.eval(CD.transformer(d['scalar']),(tuple(Fn(f.n,f.p,ctx) for f in fns),))
            assert tuple(exact.invoke(fn,(z[0],)) for z in rs)==vv
            actual=exact.eval(d['program'],(fns,*ctx))
            if cross:
                assert len(set(vv))==1 and actual==vv[0];outctx.append(actual)
            else:
                method=ds[d['method']];anchors=decode(o['anchors'])
                assert o['method']==d['method'] and anchors==decode(d['anchors']) and method['arity']==len(anchors)+2
                ck=[(z[0],y) for z,y in zip(rs,vv) if z[0] not in anchors];assert len(ck)>=4
                assert len(set(vv))>=2
                for x,y in ck:
                    assert exact.eval(method['program'],(fn,y,*anchors))==x;counts['method_checks']+=1
                z=exact.eval(method['program'],(fn,target,*anchors));assert actual==z
                assert exact.eval(ports[0],(*ctx,z))==exact.eval(ports[1],(*ctx,z));predictions.append((ctx,z))
        if cross:
            assert len(set(outctx))>=2 and R.decode(o['anchor'])==R.decode(d['anchor'])
            counts['joint_context_checks']+=len(gs)
        else:
            assert tuple(predictions)==tuple((decode(ctx),R.decode(z)) for ctx,z in o['predictions'])
            counts['section_context_checks']+=len(gs)
        return chosen,order
    def binding_key(o,cross,name):return (key(o,cross),name,tup(o['ports']))
    def terminal(chain,values):
        # Only generated terminal restoration programs may return witnesses.
        matches=[s for s in states.values() if not s.edges and canon(s.chain)==canon(chain)]
        assert matches
        for s in matches:
            defaults=tuple(domains[i][0] if domains[i][0] is not None else 0 for i in s.active)
            if tuple(exact.eval(p,defaults) for p in s.restore)==values:return
        raise AssertionError('terminal reconstruction')
    for e in r['events']:
        kind=e['kind']
        if kind=='hypergraph':
            assert e['problem']==r['record'] and canon({k:e[k] for k in ev})==canon(ev)
        elif kind=='initial':
            check_state(initial,e);states[e['state']]=initial
        elif kind in ('section_observed','cross_observed'):verify_obs(e,kind=='cross_observed')
        elif kind in ('section_defined','cross_defined'):
            cross=kind=='cross_defined';k=e['name'];d=dict(e['definition']);d['scalar']=tup(d['scalar']);d['program']=tup(d['program'])
            assert k not in ds and tuple(dict.fromkeys(D.deps(d['program'])))==tuple(d['dependencies']) and all(q in ds for q in d['dependencies'])
            target=R.decode(d['target'])
            if cross:
                assert d['kind']=='cross_projection' and d['program']==H.cross_program(d['arity'],d['ports'],d['scalar'],R.decode(d['anchor']))
                assert H.cross_name(d['arity'],d['ports'],d['program'],target)==k
            else:
                assert d['kind']=='hypersection' and d['program']==H.section_program(d['arity'],d['ports'],d['scalar'],d['method'],target,decode(d['anchors']))
                assert H.section_name(d['arity'],d['ports'],d['program'])==k
            validate(d,d['origin'],cross)
            ds[k]=d;(b.crosses if cross else b.sections)[k]=d;counts[kind]+=1
        elif kind in ('section_binding','cross_binding'):
            cross=kind=='cross_binding';k=e['name'];assert e['inherited']==(k in old)
            validate(ds[k],e,cross);bindings[binding_key(e,cross,k)]=e;counts[kind]+=1
        elif kind in ('reduced','cross_reduced'):
            cross=kind=='cross_reduced';s=states[e['parent']];z=state_wire(e['data']);step=z.chain[-1]
            assert canon(z.chain[:-1])==canon(s.chain)
            focus=step['local_focus'];assert step['focus']==s.active[focus]
            paths=tup(step['edges']) if cross else (tup(step['edge']),)
            k=step['cross'] if cross else step['section'];order=tup(step['order']);ports=tup(step['ports'])
            assert ((e['parent'],paths,focus),k,ports) in bindings
            if cross:
                expr=D.call(k,('tuple',*(D.lam(len(order),p) for p in ports)),*(D.arg(i) for i in order[:-1]))
                edge=H.Edge(('cross',k,paths,s.active[focus]),(expr,D.literal(R.decode(ds[k]['target']))))
                expected=H.State(s.active,(*s.edges,edge),s.restore,z.chain)
            else:
                keep=tuple(i for i in range(len(s.active)) if i!=focus)
                expr=D.call(k,('tuple',*(D.lam(len(order),p) for p in ports)),*(D.arg(keep.index(i)) for i in order[:-1]))
                rs=tuple(expr if i==focus else D.arg(keep.index(i)) for i in range(len(s.active)));es=[]
                for edge in s.edges:
                    if edge.key==paths[0]:continue
                    sides=tuple(sub(p,rs) for p in edge.sides)
                    if not set().union(*(free(p) for p in sides)):assert exact.eval(sides[0],())==exact.eval(sides[1],())
                    else:es.append(H.Edge(edge.key,sides))
                expected=H.State(tuple(s.active[i] for i in keep),tuple(es),tuple(sub(p,rs) for p in s.restore),z.chain)
            check_state(expected,e);states[e['state']]=expected;counts[kind]+=1
        elif kind=='root_rejected':
            values=decode(e['values']);assert list(values) not in oracle[r['record']]['witnesses'];terminal(e['chain'],values)
            b.credit(e['chain'],False);counts['root_rejections']+=1
        elif kind=='certified':
            assert w is not None and e['proof']==r['proof'] and e['task']==r['task'] and e['winner']==r['winner']
            chain=e['winner']['chain'];terminal(chain,w)
            assert e['winner']['inherited_sections']==sum(q.get('section') in old for q in chain)
            assert e['winner']['inherited_crosses']==sum(q.get('cross') in old for q in chain)
            b.credit(chain,True)
            if any(q['kind']=='cross' for q in chain):counts['joint_root_winners']+=1
            if e['winner']['inherited_crosses']:counts['inherited_joint_root_winners']+=1
            counts['root_section_steps']+=sum(q['kind']=='section' for q in chain)
        else:raise AssertionError(kind)
    assert len(set(b.sections)-old_s)==r['new_sections'] and len(set(b.crosses)-old_c)==r['new_crosses']
    exact.clear()
data=read('cp70.json');b=H.Book(prior)
for r in data['training']:
    audit(r,b);print('audited',r['mode'],r['record'],flush=True)
assert canon(b.snapshot())==canon(data['training_book'])
for r in data['results']:
    b=H.Book(prior) if r['mode']=='seed_only' else H.import_book(data['training_book'])
    if r['mode']=='cross_removed':
        gone=set(b.crosses);b.crosses={};b.stats=collections.Counter({k:v for k,v in b.stats.items() if k[0] not in gone})
    audit(r,b);print('audited',r['mode'],r['record'],r['cap'],flush=True)
s=dict(counts=dict(counts),false_positive=0,reproduced=sha(P/'cp70.json'),
    training=dict(proofs=sum(r['status']=='certified' for r in data['training']),paid=sum(r['paid'] for r in data['training']),sections=len(data['training_book']['sections']),crosses=len(data['training_book']['crosses'])),test={})
for cap in freeze['test_caps']:
    z=s['test'][str(cap)]={}
    for mode in sorted({r['mode'] for r in data['results']}):
        rs=[r for r in data['results'] if r['cap']==cap and r['mode']==mode];ws=[r for r in rs if r['status']=='certified']
        z[mode]=dict(proofs=len(ws),total=len(rs),paid=sum(r['paid'] for r in rs),solved=[r['record'] for r in ws],
            joint_winners=sum(any(q['kind']=='cross' for q in r['winner']['chain']) for r in ws),inherited_joint_winners=sum(bool(r['winner']['inherited_crosses']) for r in ws))
    z['experienced_only']=sorted(set(z['experienced']['solved'])-set(z['seed_only']['solved']))
    z['seed_only_only']=sorted(set(z['seed_only']['solved'])-set(z['experienced']['solved']))
s['rows']=[dict(id=r['record'],mode=r['mode'],cap=r['cap'],paid=r['paid'],status=r['status'],family=oracle[r['record']]['family'],arity=oracle[r['record']]['arity'],truth=oracle[r['record']]['truth'],inherited_sections=r.get('winner',{}).get('inherited_sections'),inherited_crosses=r.get('winner',{}).get('inherited_crosses')) for r in data['training']+data['results']]
(P/'audit.json').write_text(json.dumps(s,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in s.items() if k!='rows'},indent=2))
