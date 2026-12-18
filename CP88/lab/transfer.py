"""Experimental transfer at three levels: request, procedure, and justification."""
from itertools import product,permutations
from copy import deepcopy
from lab import Arena,make,raw,put,match,subst,audit
from primitive import require,verify
from compare_b import compare,interface,inline
from join_trial import prioritize
from blind import checker,search_panel
from probe import problem

def task(rel,op,n=2):
    p=problem(rel,op)
    pts=list('abcdefghijk')
    p['facts']=[[rel,pts[i],pts[i+1]] for i in range(n)]
    p['goal']=[rel,'a',pts[n]]
    return p

def associative(op):
    return problem('p',op)['eq'][0]

def learn(a):
    source=problem()
    training=search_panel(source)
    other=problem('R')
    other.update(facts=[['R','u','v'],['R','v','w']],goal=['R','u','w'])
    confirm=search_panel(other,saved=[training['program']],cap=0)
    require(confirm['proof'])
    return (compare(a,interface(a,source),interface(a,other)),training)

def placement(a,report,p):
    # prioritize also supplies a fallback. Recheck the proposed interface.
    from compare_b import score_factory
    stats=dict(pairs=0,visits=0)
    gen=prioritize(a,report,p,stats)
    tree=next(gen)
    score,_=score_factory(a,report,p)
    return tree if score(tree)==0 else None

def translate(a,program,src,tgt):
    # Compare actual operations in both definitions, not external domain names.
    result=compare(a,make(a,src['laws'][0]),make(a,tgt['laws'][0]))
    require(not a.value(result.args[-1]))
    ops={}
    for row in result.args[3].children:
        _,old,new=row.args
        require(old.kind==new.kind=='symbol')
        ops[old.atom]=new.atom
    def apply(t):
        if isinstance(t,list):
            return [ops.get(t[0],t[0]),*map(apply,t[1:])]
        return t
    return [program[0],program[1],apply(program[2])],ops

def membership(t,sort,n,closures):
    """Proof tree for W(t), starting with W(@i), using supplied W closure."""
    if type(t)==str:
        require(t in ['@'+str(i) for i in range(n)])
        return ['given',sort,t]
    require(type(t)==list and len(t)==3 and [sort,t[0]] in closures)
    return ['closed',sort,t[0],*(membership(x,sort,n,closures) for x in t[1:])]

def guarded(p,cert,sort,closures):
    # Structural replay on the underlying carrier, then a separate sort proof.
    verify(p,cert)
    w=cert['proof']['witness']['?answer']
    return membership(w,sort,len(p['facts']),closures)

def test_program(p,program,tree,sort,closures):
    path,w=inline(program,tree,len(p['facts']))
    accept,_,record=checker(p,([program[0]],(),[w]))
    args=(0,path,0)
    out=dict(path=path,witness=w,equation=False,proved=False)
    if accept(args):
        cert=record(args)
        out.update(equation=True,certificate=cert)
        try:
            proof=guarded(p,cert,sort,closures)
        except ValueError:
            return out
        out.update(proved=True,membership=proof)
    return out

def supports(p,program,tree,sort,closures):
    # Use a tautology to keep action indices stable. Evidence is program-relative.
    values={}
    for i in range(len(p['eq'])):
        q=deepcopy(p)
        q['eq'][i][1]=q['eq'][i][0]
        values['remove law '+str(i)]=test_program(q,program,tree,sort,closures)['proved']
    for i in range(len(closures)):
        values['remove closure '+str(i)]=test_program(p,program,tree,sort,closures[:i]+closures[i+1:])['proved']
    return values

def plain_case(p,op):
    # Supplied definitions for plain equations, no existential witnesses.
    def sides(s):
        _,x,y=s
        return [[op,x,y],x] if op else [x,y]
    l,r=sides(p['goal'])
    return dict(start=l,goal=r,rules=[sides(s) for s in p['facts']]+p['eq'])

def plain_replay(case,script):
    """Execute a fixed proposal. No path search. Independently replay success."""
    a=Arena()
    t=make(a,case['start'])
    steps=[]
    for j,d,path in script:
        if j>=len(case['rules']):
            return None
        x=t
        for k in path:
            if k>=len(x.args):
                return None
            x=x.args[k]
        env={}
        src,dst=[make(a,z) for z in case['rules'][j]][::1 if d==0 else -1]
        if not match(src,x,env):
            return None
        t=put(a,t,path,subst(a,dst,env))
        steps.append([j,d,list(path),raw(t)])
    if raw(t)!=case['goal']:
        return None
    cert=dict(steps=steps,witness={})
    audit(case,cert)
    return cert

def find_plain(case,depth=4):
    # Breadth-first state search reuses the archived laboratory. Explicitly
    # separate it from blind whole-submission counts.
    from lab import search
    rec=search(case,'breadth',500)
    require(rec['steps'] is not None)
    audit(case,rec)
    script=tuple((j,d,tuple(pos)) for j,d,pos,_ in rec['steps'])
    require(plain_replay(case,script) is not None)
    return script,rec

def expand_plain(script,tree,n):
    # Same inliner as witness panel. Dummy leaf ignored after path construction.
    return inline([None,script,'@0'],tree,n)[0]

def counterexample(xs,rel):
    for x,y,z in product(xs,repeat=3):
        if rel(x,y) and rel(y,z) and not rel(x,z):
            return dict(values=[x,y,z],truth=[bool(rel(x,y)),bool(rel(y,z)),bool(rel(x,z))])
    return None

def synthesize(a,src,sprog,tgt,tprog):
    """Learn a positional edit by joining corresponding changed value pairs.
    A program is stored as B data. Inputs here are B applications.
    """
    d=compare(a,make(a,src['laws'][0]),make(a,tgt['laws'][0]))
    e=compare(a,a.datum(sprog),a.datum(tprog))
    links=[]
    for row in e.args[3].children:
        addr,x,y=row.args
        require(x.kind==y.kind=='atom')
        choices=[k for k,u,v in (r.args for r in d.args[3].children)
                 if u.kind==v.kind=='symbol' and (u.atom,v.atom)==(x.atom,y.atom)]
        require(len(choices)==1)
        links.append(a.call('copy',choices[0],addr))
    return a.call('transform',a.datum(sprog),a.seq(*links))

def apply_transform(a,recipe,p):
    law=make(a,p['laws'][0])
    updates={}
    for item in recipe.args[1].children:
        src,dst=map(a.value,item.args)
        v=law
        for j in src:
            require(j<=len(v.children))
            v=v.children[j-1]
        require(v.kind=='symbol')
        updates[dst]=a.atom(v.atom)
    def visit(x,k=()):
        if k in updates:
            return updates[k]
        if not x.children:
            return x
        return a.make(x.kind,tuple(visit(t,k+(i,)) for i,t in enumerate(x.children,1)))
    return a.value(visit(recipe.args[0]))
