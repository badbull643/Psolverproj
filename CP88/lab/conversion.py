"""Small single-sorted fragment. Trusted inputs use binary relations on atoms.
A definition [R,S] abbreviates R(u,v) iff S(u,v).
[R,L,H] abbreviates R(u,v) iff exists w. L=H with $u,$v,$w placeholders.
All operations are total. ? and @ are reserved for search and eigenconstants.
"""
from itertools import combinations
from lab import Arena, make, raw, subst, search, audit

def require(ok):
    if not ok:
        raise ValueError("invalid derivation")

def validate(p):
    def name(t):
        require(type(t)==str and bool(t) and t[0] not in '?@$')
    def term(t,allowed):
        if isinstance(t,str):
            if t in allowed:
                return {t}
            name(t)
            return set()
        require(type(t)==list and len(t)>1)
        name(t[0])
        return set().union(*(term(c,allowed) for c in t[1:]))
    for row in p['facts']+[p['goal']]:
        require(len(row)==3)
        for x in row:
            name(x)
    seen=set()
    for d in p['defs']:
        name(d[0])
        require(d[0] not in seen and len(d) in (2,3))
        seen.add(d[0])
        if len(d)==2:
            name(d[1])
        else:
            placeholders={'$u','$v','$w'}
            require(term(d[1],placeholders)|term(d[2],placeholders)==placeholders)
    for l,r in p['laws']:
        require(term(l,{'?i','?j','?k'})==term(r,{'?i','?j','?k'}))

def expand(a,statement,defs,w):
    r,u,v=statement
    route=[]
    while r in defs and r not in route:
        route.append(r)
        d=defs[r]
        if len(d)==2:
            r=d[1]
            continue
        env={k:a.atom(t) for k,t in zip(('?u','?v','?w'),(u,v,w))}
        def template(t):
            if isinstance(t,str):
                return '?'+t[1:] if t.startswith('$') else t
            return [t[0],*map(template,t[1:])]
        eq=[raw(subst(a,make(a,template(t)),env)) for t in d[1:]]
        return route,eq
    return None

def check(p,cert):
    """Reconstruct every obligation independently from the original problem."""
    validate(p)
    g=p['goal']
    if 'given' in cert:
        i=cert['given']
        require(type(i)==int and 0<=i<len(p['facts']) and p['facts'][i]==g)
        return
    def derive(row,route,w):
        r,u,v=row
        require(len(set(route))==len(route))
        for n,label in enumerate(route):
            require(label==r)
            d=next((d for d in p['defs'] if d[0]==r),None)
            require(d is not None)
            if len(d)==2:
                r=d[1]
                continue
            require(n==len(route)-1)
            def instantiate(x):
                if isinstance(x,list):
                    return [x[0],*map(instantiate,x[1:])]
                return {'$u':u,'$v':v,'$w':w}.get(x,x)
            return list(map(instantiate,d[1:]))
        raise ValueError('incomplete route')
    equations=[]
    seen=set()
    for i,path in cert['use']:
        require(type(i)==int and 0<=i<len(p['facts']) and i not in seen)
        seen.add(i)
        equations.append(derive(p['facts'][i],path,'@'+str(i)))
    terms=derive(g,cert['route'],'?answer')
    side=cert['side']
    require(type(side)==int and side in (0,1) and '?answer' not in str(terms[side]))
    audit(dict(start=terms[side],goal=terms[1-side],rules=equations+p['laws']),cert['proof'])

def solve(p,cap=128,learner=None):
    validate(p)
    if p['goal'] in p['facts']:
        return {'given':p['facts'].index(p['goal'])},0
    a=Arena()
    defs={d[0]:d for d in p['defs']}
    query=expand(a,p['goal'],defs,'?answer')
    if not query:
        return None,0
    route,terms=query
    options=[]
    for i,f in enumerate(p['facts']):
        item=expand(a,f,defs,'@'+str(i))
        if item:
            options.append((i,*item))
    # Try increasingly large subsets. Identical symbols break ties only.
    options.sort(key=lambda x:-len(set(p['facts'][x[0]])&set(p['goal'])))
    if learner is not None:
        perm,handle=learner.menu([learner.a.datum(p['facts'][i]) for i,_,_ in options])
        options=[options[i] for i in perm]
    spent=0
    for size in range(len(options)+1):
        for block in combinations(options,size):
            for side in range(2):
                if '?answer' in str(terms[side]):
                    continue
                case=dict(start=terms[side],goal=terms[1-side],
                          rules=[e for i,path,e in block]+p['laws'])
                out=search(case,'fair',min(24,cap-spent))
                spent+=out['expansions']
                if learner is not None:
                    for option in block:
                        learner.attempt(handle,perm[options.index(option)],out['steps'] is not None,
                                        out['expansions'])
                if out['steps'] is not None:
                    cert=dict(use=[[i,path] for i,path,e in block],route=route,
                              side=side,proof=out)
                    check(p,cert)
                    return cert,spent
                if spent>=cap:
                    return None,spent
    return None,spent

def rename(t,mapping):
    if isinstance(t,list):
        return [rename(x,mapping) for x in t]
    if isinstance(t,dict):
        return {k:rename(v,mapping) for k,v in t.items()}
    return mapping.get(t,t)

def learn(a,p,cert):
    check(p,cert)
    # Abstract only input constants, never operators or named constants in axioms.
    def tokens(t):
        if isinstance(t,list):
            for x in t:
                yield from tokens(x)
        else:
            yield t
    fixed=set(tokens([p['defs'],p['laws']]))|{f[0] for f in p['facts']+[p['goal']]}
    names=dict.fromkeys(x for f in p['facts']+[p['goal']] for x in f[1:] if x not in fixed)
    env={v:'$slot'+str(i) for i,v in enumerate(names)}
    return a.datum(rename([p,cert],env))

def replay(a,b,p):
    validate(p)
    pattern,trace=a.value(b)
    env={}
    for f,g in zip(pattern['facts']+[pattern['goal']],p['facts']+[p['goal']]):
        for x,y in zip(f,g):
            if x.startswith('$slot'):
                require(env.setdefault(x,y)==y)
    require(rename(pattern,env)==p)
    cert=rename(trace,env)
    check(p,cert)
    return cert

def choose(p,cap=128):
    """Each menu entry is a trusted equivalent rendering of the same relation.
    Try one consistent rendering throughout a proof. Share one state budget."""
    require('menu' in p and len(p['menu'])>0)
    history=[]
    for i,d in enumerate(p['menu']):
        require(d[0]==p['goal'][0])
        q={k:v for k,v in p.items() if k!='menu'}
        q['defs']=p['defs']+[d]
        cert,spent=solve(q,cap)
        history.append(spent)
        cap-=spent
        if cert is not None:
            result={'index':i,'derivation':cert}
            check_choice(p,result)
            return result,history
        if cap<=0:
            break
    return None,history

def check_choice(p,result):
    i=result['index']
    require(type(i)==int and 0<=i<len(p['menu']))
    d=p['menu'][i]
    require(d[0]==p['goal'][0])
    check(dict(p,defs=p['defs']+[d]),result['derivation'])
