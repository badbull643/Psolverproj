"""V208 exact residual-denotation semantics. No historical solver imports."""
import itertools,math
from . import base_objects as O,base_engine as B,semantic as S,compact_fibre as F,residual_unified as U,compact as Q
Invalid=B.Invalid
def fail(msg):raise U.Unsupported(msg)
def C(a,v):return a.call('term/const',a.datum(v))
def R(a,i):return a.call('term/index',a.call('term/var',a.atom('_compact')),C(a,i))
def sv(a,x,e,m):
    return S.scalar(a,x,e,m)
def integer(a,x,e,m):
    v=sv(a,x,e,m)
    if type(v)is not int:fail('noninteger compact carrier')
    return v
def domain(a,d,e,m):
    o=d.op;z=d.args
    def interval(x):
        l,h=O.need(x,'term/dom_integers',2);return integer(a,l,e,m),integer(a,h,e,m)
    if o=='term/dom_integers':return [interval(d)],'scalar',0
    if o=='term/dom_tuples':return [interval(q) for q in z],'tuple',0
    if o=='term/dom_sequences':
        p=interval(z[0]);n=integer(a,z[1],e,m)
        if n<0:fail('negative sequence length')
        if n>(m.cap-m.paid)//8:fail('coordinate allocation allowance')
        m.pay('compact_coordinates',n);return [p]*n,'tuple',0
    if o=='term/dom_cells':
        r,c=[integer(a,x,e,m) for x in z];return [(1,r),(1,c)],'tuple',0
    if o in ('term/dom_functions','term/dom_colourings'):
        lo,hi=interval(z[0]);n=max(0,hi-lo+1)
        p=interval(z[1]) if o=='term/dom_functions' else (0,integer(a,z[1],e,m)-1)
        if n>(m.cap-m.paid)//8:fail('coordinate allocation allowance')
        m.pay('compact_coordinates',n);return [p]*n,'tuple',lo
    if o=='term/dom_subsets':
        lo,hi=interval(z[0]);n=max(0,hi-lo+1)
        if n>(m.cap-m.paid)//8:fail('subset coordinate allocation allowance')
        m.pay('symbolic_coordinates',n);return [(0,1)]*n,'subset',lo
    if o=='term/dom_permutations':
        lo,hi=interval(z[0]);n=max(0,hi-lo+1)
        if n>(m.cap-m.paid)//8:fail('permutation coordinate allocation allowance')
        m.pay('symbolic_coordinates',n);return [(lo,hi)]*n,'permutation',0
    fail('unsupported compact carrier')
def flatten(x,op):
    if x.op==op:
        for q in x.args:yield from flatten(q,op)
    else:yield x
def lower(a,t,m):
    x,p=O.need(t,'task/evaluate',2);e=a.value(p)
    if x.op not in ('term/count','term/total','term/exists','term/forall','term/minimum','term/maximum'):fail('not compact aggregate')
    var,d,*body=x.args;name=O.need(var,'term/var',1)[0].atom
    ranges,kind,offset=domain(a,d,e,m);n=len(ranges)
    start=m.paid;allowance=max(0,min(40_000,(m.cap-start)//3))
    if not n:fail('zero-dimensional carrier not yet supported')
    # Normalize terms with lexical binding; never evaluate partially defined operations.
    def norm(q,env):
        if m.paid-start>=allowance:fail('compact normalization allowance')
        m.pay('compact_normalize');o=q.op;z=q.args
        if o=='term/const':
            v=a.value(z[0])
            if type(v) not in (int,bool):fail('noninteger compact literal')
            return C(a,v)
        if o in ('term/var','term/param'):
            k=z[0].atom
            if o=='term/var' and k==name and k not in env:
                if kind=='scalar':return R(a,0)
                fail('whole carrier value unsupported')
            v=env[k] if o=='term/var' else e[k]
            if type(v) not in (int,bool):fail('noninteger parameter')
            return C(a,v)
        if o=='term/index':
            v,j=z
            if v.op!='term/var' or v.args[0].atom!=name or name in env or kind not in ('tuple','permutation'):fail('noncompact indexed value')
            k=integer(a,norm(j,env),{},m)-offset
            if not 0<=k<n:fail('coordinate out of bounds')
            return R(a,k)
        if o=='term/card' and kind=='subset' and z[0].op=='term/var' and z[0].args[0].atom==name and name not in env:
            return balanced('term/add',[R(a,i) for i in range(n)])
        if o=='term/member' and kind=='subset' and z[1].op=='term/var' and z[1].args[0].atom==name and name not in env:
            k=integer(a,norm(z[0],env),{},m)-offset
            return C(a,False) if not 0<=k<n else combine('term/eq',[R(a,k),C(a,1)])
        if o in ('term/forall','term/exists','term/total','term/count'):
            v,carrier,*b=z;k=O.need(v,'term/var',1)[0].atom
            # only static unit integer binder; inner aggregate unfolds its local scope
            selected=kind=='subset' and carrier.op=='term/var' and carrier.args[0].atom==name and name not in env
            if selected:l,h=offset,offset+n-1
            else:
                lo,hi=O.need(carrier,'term/dom_integers',2)
                l,h=[integer(a,norm(s,env),{},m) for s in (lo,hi)]
            if max(0,h-l+1)>allowance-(m.paid-start):fail('inner expansion allowance')
            m.pay('compact_inner_rows',max(0,h-l+1))
            xs=[]
            for i in range(l,h+1):
                ne={**env,k:i}
                active=combine('term/eq',[R(a,i-offset),C(a,1)]) if selected else C(a,True)
                if o=='term/total':
                    guard=combine('term/and',[active,norm(b[1],ne)])
                    v=norm(b[0],ne) if guard.op!='term/const' or a.value(guard.args[0]) else C(a,0)
                    xs.append(combine('term/if',[guard,v,C(a,0)]))
                elif o=='term/count':xs.append(combine('term/if',[combine('term/and',[active,norm(b[0],ne)]),C(a,1),C(a,0)]))
                elif o=='term/forall':xs.append(combine('term/or',[combine('term/not',[active]),norm(b[0],ne)]))
                else:xs.append(combine('term/and',[active,norm(b[0],ne)]))
            op={'term/forall':'term/and','term/exists':'term/or','term/total':'term/add','term/count':'term/add'}[o]
            return balanced(op,xs)
        ar={'term/add':2,'term/sub':2,'term/mul':2,'term/neg':1,'term/pow':2,'term/mod':2,'term/abs':1,'term/eq':2,'term/ne':2,'term/lt':2,'term/le':2,'term/and':2,'term/or':2,'term/not':1,'term/if':3}
        if o not in ar or len(z)!=ar[o]:fail('unsupported compact syntax')
        # Preserve laziness for static guards, never normalize an unreachable branch.
        v=norm(z[0],env)
        if v.op=='term/const' and o in ('term/and','term/or','term/if'):
            b=bool(a.value(v.args[0]))
            if o=='term/if':return norm(z[1] if b else z[2],env)
            if (o=='term/and' and not b) or (o=='term/or' and b):return C(a,b)
        return combine(o,[v]+[norm(s,env) for s in z[1:]])
    def balanced(op,xs):
        if not xs:return C(a,True if op=='term/and' else False if op=='term/or' else 0)
        while len(xs)>1:xs=[combine(op,xs[i:i+2]) if i+1<len(xs) else xs[i] for i in range(0,len(xs),2)]
        return xs[0]
    def combine(o,z):
        if o=='term/if' and z[0].op=='term/const':return z[1] if a.value(z[0].args[0]) else z[2]
        if o in ('term/and','term/or'):
            for i,q in enumerate(z):
                if q.op=='term/const':
                    b=bool(a.value(q.args[0]))
                    if (o=='term/and' and not b) or (o=='term/or' and b):return C(a,b)
                    # Dynamic comparison/boolean nodes already Boolean; numeric terms need explicit coercion.
                    other=z[1-i]
                    if other.op in ('term/eq','term/ne','term/le','term/lt','term/and','term/or','term/not'):return other
                    return a.call('term/ne',other,C(a,0))
        if o in ('term/and','term/or') and all(q.op=='term/const' for q in z):return C(a,bool(S.exact_op(o[5:],[a.value(q.args[0]) for q in z],m)))
        if o in ('term/mod','term/pow'):
            if z[1].op!='term/const':fail('nonstatic partial operation')
            v=a.value(z[1].args[0])
            if type(v)is not int or (o=='term/mod' and v<=0) or (o=='term/pow' and not 0<=v<=64):fail('non-total operation')
        if all(q.op=='term/const' for q in z):return C(a,S.exact_op(o[5:],[a.value(q.args[0]) for q in z],m))
        return a.call(o,*z)
    guard=norm(body[-1],{})
    if x.op=='term/forall':guard=a.call('term/not',guard)
    gs=list(flatten(guard,'term/and'))
    if kind=='subset':
        k=d.args[1]
        if not (k.op=='term/const' and a.value(k.args[0]) is None):
            gs.append(combine('term/eq',[balanced('term/add',[R(a,i) for i in range(n)]),norm(k,{})]))
    if kind=='permutation':
        lo,hi=ranges[0]
        for k in range(lo,hi+1):
            m.pay('symbolic_permutation_requirement',n)
            xs=[combine('term/if',[combine('term/eq',[R(a,i),C(a,k)]),C(a,1),C(a,0)]) for i in range(n)]
            gs.append(combine('term/eq',[balanced('term/add',xs),C(a,1)]))
    # For bool conjunction flatten, different syntactic guards may repeat;
    # keep multiplicity of score factors and every guard (idempotent mass).
    ss=list(signed(a,norm(body[0],{}),m)) if x.op in ('term/total','term/minimum','term/maximum') else []
    return a.datum(tuple(ranges)),a.seq(*gs),a.seq(*ss)

def signed(a,x,m,k=1):
    m.pay('symbolic_signed')
    if x.op=='term/add':
        for q in x.args:yield from signed(a,q,m,k)
    elif x.op=='term/sub':
        yield from signed(a,x.args[0],m,k);yield from signed(a,x.args[1],m,-k)
    elif x.op=='term/neg':yield from signed(a,x.args[0],m,-k)
    elif x.op=='term/mul' and any(q.op=='term/const' and type(a.value(q.args[0]))is int for q in x.args):
        i=0 if x.args[0].op=='term/const' and type(a.value(x.args[0].args[0]))is int else 1
        yield from signed(a,x.args[1-i],m,k*a.value(x.args[i].args[0]))
    else:yield x if k==1 else a.call('term/mul',C(a,k),x)

def statistic_task(a,t,m):
    x,p=O.need(t,'task/evaluate',2)
    if x.op not in ('term/count','term/total','term/exists','term/forall','term/minimum','term/maximum'):fail('not statistic aggregate')
    # Cheap syntactic eligibility: a global aggregate, subset/permutation or optimum.
    def candidate(q):
        m.pay('symbolic_admission')
        return q.op in ('term/total','term/count','term/card','term/dom_subsets','term/dom_permutations') or any(candidate(c) for c in q.args)
    if x.op not in ('term/minimum','term/maximum') and not (candidate(x.args[1]) or candidate(x.args[-1])):fail('no syntactic statistic')
    ranges,gs,ss=lower(a,t,m);ds=a.value(ranges)
    if not any(max(0,h-l+1)>0 for l,h in ds):fail('empty statistic carrier')
    if len(ds)<2:fail('not a multicoordinate statistic')
    return B.req(a,'symbolic-statistic',ranges,gs,ss,a.symbol(x.op))

def order(a,t,m):
    ranges,gs,ss,op=O.need(t,'task/symbolic-statistic',4)
    ds=a.value(ranges)
    m.pay('symbolic_order',len(ds))
    return a.datum(tuple(range(len(ds))))

def statistic(a,t,ord0,m):
    cap=m.cap; m.cap=min(cap,m.paid+max(1000,(cap-m.paid)*3//4))
    try:return _statistic(a,t,ord0,m)
    except U.Stop as e:
        if str(e)=='paid cap' and m.cap<cap:fail('statistic trial allowance')
        raise
    finally:m.cap=cap

def _statistic(a,t,ord0,m):
    ranges,gs,ss,op=O.need(t,'task/symbolic-statistic',4)
    ds=a.value(ranges);n=len(ds);ord0=a.value(ord0);op=op.atom
    if tuple(sorted(ord0))!=tuple(range(n)):fail('statistic order cover')
    if op not in ('term/count','term/total','term/exists','term/forall','term/minimum','term/maximum'):fail('statistic aggregation')
    if any(l>h for l,h in ds):return False if op=='term/exists' else True if op=='term/forall' else 0 if op in ('term/count','term/total') else fail('empty optimum')
    positions={j:i for i,j in enumerate(ord0)}
    # Every factor is evaluated exactly on its support. No inferred numerical identities.
    events=[[] for _ in range(n+1)];cops=[];front=[set() for _ in range(n+1)]
    lows=[];highs=[]
    def factor(x,kind,j=-1):
        sc=tuple(sorted(Q.scope(a,x,n,m)));pos=max((positions[k]+1 for k in sc),default=0)
        cost=Q.size(ds,sc)
        if cost*6>min(60_000,m.cap-m.paid):fail('statistic local table allowance')
        tab={};z=[0]*n;lo=hi=None
        for row in Q.rows(ds,sc):
            m.pay('symbolic_factor_row')
            for k,v in zip(sc,row):z[k]=v
            v=S.scalar(a,x,{'_compact':tuple(z)},m)
            if kind=='guard':v=bool(v)
            elif type(v)is not int:fail('noninteger statistic')
            tab[row]=v
            if kind=='counter':lo=v if lo is None else min(lo,v);hi=v if hi is None else max(hi,v)
        events[pos].append((kind,j,sc,tab))
        if kind=='counter':lows[j][pos]+=lo;highs[j][pos]+=hi
        for k in sc:
            for p in range(positions[k]+1,pos):
                m.pay('symbolic_frontier');front[p].add(k)
    specs=[]
    for g in gs.args:
        if g.op in ('term/eq','term/ne','term/le','term/lt'):
            ts=list(signed(a,g.args[0],m))+list(signed(a,g.args[1],m,-1))
            scopes=[Q.scope(a,q,n,m) for q in ts];union=set().union(*scopes)
            if len(union)>=2 and all(len(s)<len(union) for s in scopes) and len(ts)>1:
                j=len(cops);cops.append(g.op);lows.append([0]*(n+1));highs.append([0]*(n+1))
                for q in ts:specs.append((q,'counter',j))
                continue
        specs.append((g,'guard',-1))
    if not cops and op not in ('term/minimum','term/maximum'):fail('no additive residual constraint')
    for q,kind,j in specs:factor(q,kind,j)
    for q in ss.args:factor(q,'score')
    for j in range(len(cops)):
        for p in range(n-1,-1,-1):
            m.pay('symbolic_suffix_bound');lows[j][p]+=lows[j][p+1];highs[j][p]+=highs[j][p+1]
    front=[tuple(sorted(f)) for f in front]
    def bounds(v,op,lo,hi):
        lo+=v;hi+=v
        if op=='term/eq':return lo<=0<=hi,lo==hi==0
        if op=='term/ne':return not (lo==hi==0),hi<0 or lo>0
        if op=='term/le':return lo<=0,hi<=0
        return lo<0,hi<0
    def advance(z,cs,p):
        cs=list(cs);score=0
        for kind,j,sc,tab in events[p]:
            m.pay('symbolic_factor_probe')
            if kind=='counter' and cs[j] is None:continue
            v=tab[tuple(z[i] for i in sc)]
            if kind=='guard':
                if not v:return None
            elif kind=='score':score+=v
            else:cs[j]+=v
        for j,k in enumerate(cops):
            if cs[j] is None:continue
            m.pay('symbolic_residual_bound')
            l,h=(lows[j][p+1],highs[j][p+1]) if p<n else (0,0)
            ok,done=bounds(cs[j],k,l,h)
            if not ok:return None
            if done:cs[j]=None
        return tuple(cs),score
    z=[0]*n;initial=advance(z,(0,)*len(cops),0)
    states={} if initial is None else {((),initial[0]):(1,initial[1])}
    for p,i in enumerate(ord0,1):
        new={}
        # Charge each attempted transition; bounded work even for gigantic carriers.
        width=ds[i][1]-ds[i][0]+1
        if len(states)*width>m.cap-m.paid:fail('statistic transition lower bound')
        for (row,cs),(mass,agg) in states.items():
            for j,v in zip(front[p-1],row):z[j]=v
            for v in range(ds[i][0],ds[i][1]+1):
                m.pay('symbolic_transition');z[i]=v
                r=advance(z,cs,p)
                if r is None:continue
                rs,score=r;k=(tuple(z[j] for j in front[p]),rs)
                if op=='term/total':val=agg+mass*score
                elif op in ('term/minimum','term/maximum'):val=agg+score
                else:val=0
                old=new.get(k)
                if old is not None:
                    m.pay('symbolic_merge');om,ov=old
                    val=min(ov,val) if op=='term/minimum' else max(ov,val) if op=='term/maximum' else ov+val
                    new[k]=(om+mass,val)
                else:new[k]=(mass,val)
        states=new
    if any(row or any(v is not None for v in cs) for row,cs in states):fail('unfinished statistic')
    mass=sum(x[0] for x in states.values())
    if op=='term/count':return mass
    if op=='term/exists':return mass>0
    if op=='term/forall':return mass==0
    if op=='term/total':return sum(x[1] for x in states.values())
    if not mass:fail('empty statistic optimum')
    return (min if op=='term/minimum' else max)(x[1] for x in states.values())
