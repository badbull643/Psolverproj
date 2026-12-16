"""Local compact finite denotation contracts, no scheduler or legacy imports.
Syntax lowering, scope partition, exact local factor tables, and explicit
elimination orders are checked independently of the supplied B rules.
"""
import itertools,math
from . import base_objects as O,base_engine as B,semantic as S,compact_fibre as F,residual_unified as U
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
    fail('unsupported compact carrier')
def flatten(x,op):
    if x.op==op:
        for q in x.args:yield from flatten(q,op)
    else:yield x
def lower(a,t,m):
    x,p=O.need(t,'task/evaluate',2);e=a.value(p)
    if x.op not in ('term/count','term/total','term/exists','term/forall'):fail('not compact aggregate')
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
            if v.op!='term/var' or v.args[0].atom!=name or name in env or kind!='tuple':fail('noncompact indexed value')
            k=integer(a,norm(j,env),{},m)-offset
            if not 0<=k<n:fail('coordinate out of bounds')
            return R(a,k)
        if o in ('term/forall','term/exists','term/total','term/count'):
            v,carrier,*b=z;k=O.need(v,'term/var',1)[0].atom
            # only static unit integer binder; inner aggregate unfolds its local scope
            lo,hi=O.need(carrier,'term/dom_integers',2)
            l,h=[integer(a,norm(s,env),{},m) for s in (lo,hi)]
            if max(0,h-l+1)>allowance-(m.paid-start):fail('inner expansion allowance')
            m.pay('compact_inner_rows',max(0,h-l+1))
            xs=[]
            for i in range(l,h+1):
                ne={**env,k:i}
                if o=='term/total':
                    guard=norm(b[1],ne)
                    v=norm(b[0],ne) if guard.op!='term/const' or a.value(guard.args[0]) else C(a,0)
                    xs.append(combine('term/if',[guard,v,C(a,0)]))
                elif o=='term/count':xs.append(combine('term/if',[norm(b[0],ne),C(a,1),C(a,0)]))
                else:xs.append(norm(b[0],ne))
            op={'term/forall':'term/and','term/exists':'term/or','term/total':'term/add','term/count':'term/add'}[o]
            if not xs:return C(a,True if o=='term/forall' else False if o=='term/exists' else 0)
            # balanced tree avoids recursion depth for large static local binders
            while len(xs)>1:xs=[combine(op,xs[i:i+2]) if i+1<len(xs) else xs[i] for i in range(0,len(xs),2)]
            return xs[0]
        ar={'term/add':2,'term/sub':2,'term/mul':2,'term/neg':1,'term/pow':2,'term/mod':2,'term/abs':1,'term/eq':2,'term/ne':2,'term/lt':2,'term/le':2,'term/and':2,'term/or':2,'term/not':1,'term/if':3}
        if o not in ar or len(z)!=ar[o]:fail('unsupported compact syntax')
        # Preserve laziness for static guards, never normalize an unreachable branch.
        v=norm(z[0],env)
        if v.op=='term/const' and o in ('term/and','term/or','term/if'):
            b=bool(a.value(v.args[0]))
            if o=='term/if':return norm(z[1] if b else z[2],env)
            if (o=='term/and' and not b) or (o=='term/or' and b):return C(a,b)
        return combine(o,[v]+[norm(s,env) for s in z[1:]])
    def combine(o,z):
        if o=='term/if' and z[0].op=='term/const':return z[1] if a.value(z[0].args[0]) else z[2]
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
    # For bool conjunction flatten, different syntactic guards may repeat;
    # keep multiplicity of score factors and every guard (idempotent mass).
    ss=list(flatten(norm(body[0],{}),'term/add')) if x.op=='term/total' else []
    return a.datum(tuple(ranges)),a.seq(*gs),a.seq(*ss)
def scope(a,x,n,m):
    m.pay('compact_scope')
    if x.op=='term/index':
        v,j=O.need(x,'term/index',2)
        if O.need(v,'term/var',1)[0].atom!='_compact':fail('foreign coordinate')
        k=O.need(j,'term/const',1)[0].atom
        if type(k)is not int or not 0<=k<n:fail('foreign coordinate')
        return {k}
    if x.op=='term/const':return set()
    if x.op not in ('term/add','term/sub','term/mul','term/neg','term/pow','term/mod','term/abs','term/eq','term/ne','term/lt','term/le','term/and','term/or','term/not','term/if'):fail('foreign expression')
    return set().union(*(scope(a,q,n,m) for q in x.args))
def partition(a,t,m):
    ranges,gs,ss=lower(a,t,m);ds=a.value(ranges);n=len(ds)
    parent=list(range(n))
    def find(i):
        while parent[i]!=i:i=parent[i]
        return i
    factors=[]
    for score,xs in ((False,gs),(True,ss)):
        for x in xs.args:
            s=sorted(scope(a,x,n,m));factors.append((score,x,s))
            for j in s[1:]:parent[find(j)]=find(s[0]);m.pay('compact_union')
    groups={}
    for i in range(n):groups.setdefault(find(i),[]).append(i)
    out=[]
    for group in sorted(groups.values()):
        # Constants attached exactly once.
        g=[];s=[]
        for score,x,dep in factors:
            if (dep and dep[0] in group) or (not dep and 0 in group):
                (s if score else g).append(x)
            m.pay('compact_partition')
        out.append(B.req(a,'compact-component',ranges,a.datum(tuple(group)),a.seq(*g),a.seq(*s)))
    return a.seq(*out)
def component(a,t):
    ranges,group,g,s=O.need(t,'task/compact-component',4)
    ds=a.value(ranges);ix=a.value(group)
    if not ix or tuple(sorted(set(ix)))!=ix or any(type(i)is not int or not 0<=i<len(ds) for i in ix):fail('component scope')
    return ranges,ds,ix,g,s
def fibre(a,t,m):
    ranges,ds,ix,g,s=component(a,t)
    if len(ix)!=1:fail('not a single-coordinate fibre')
    # Use the local V207 prototype only with a synthetic explicit tuple.
    v=a.call('term/var',a.atom('_compact'));d=a.call('term/dom_tuples',*(a.call('term/dom_integers',C(a,l),C(a,h)) for l,h in ds))
    x=a.call('term/count',v,d,C(a,True));i=ix[0];lo,hi=ds[i]
    old=B.req(a,'compact-component',x,a.datum({}),a.atom(i),g,s,a.atom(lo),a.atom(hi))
    # scope is enforced by root partition and recomputed here for each factor
    for q in g.args+s.args:
        if not scope(a,q,len(ds),m)<=set(ix):fail('foreign fibre factor')
    return F.fibre(a,old,'progression',m)
def rows(ds,ix):
    return itertools.product(*(range(ds[i][0],ds[i][1]+1) for i in ix))
def size(ds,ix):return math.prod(max(0,ds[i][1]-ds[i][0]+1) for i in ix)
def table_tasks(a,t,m):
    ranges,ds,ix,g,s=component(a,t)
    ts=[]
    for score,xs in ((False,g),(True,s)):
        for x in xs.args:
            sc=tuple(sorted(scope(a,x,len(ds),m)))
            if not set(sc)<=set(ix):fail('foreign table factor')
            ts.append(B.req(a,'compact-table',ranges,a.datum(sc),x,a.atom(score)))
    # free coordinates receive unit factors, even when no predicate mentions them.
    covered=set().union(*(set(a.value(q.args[1])) for q in ts))
    for i in ix:
        if i not in covered:ts.append(B.req(a,'compact-table',ranges,a.datum((i,)),C(a,True),a.atom(False)))
    # Meter lower bound before consuming large enumeration, allow fallback.
    cost=sum(size(ds,a.value(q.args[1])) for q in ts)
    if cost*16>m.cap-m.paid:fail('table lower bound exceeds budget')
    return a.seq(*ts)
def table(a,t,m):
    ranges,sc,x,is_score=O.need(t,'task/compact-table',4);ds=a.value(ranges);ix=a.value(sc)
    if type(is_score.atom)is not bool or not scope(a,x,len(ds),m)<=set(ix) or tuple(sorted(set(ix)))!=ix:fail('table scope')
    m.pay('compact_table_rows',size(ds,ix));out=[]
    for r in rows(ds,ix):
        z=[0]*len(ds)
        for k,v in zip(ix,r):z[k]=v
        v=S.scalar(a,x,{'_compact':tuple(z)},m)
        if is_score.atom:
            if type(v)is not int:fail('noninteger compact score')
            p=(1,v)
        else:p=(int(bool(v)),0)
        out.append(p)
    return a.datum((ix,tuple(out)))
def order_scopes(ds,ix,scopes,m):
    order=[];groups=[set(x) for x in scopes];remaining=set(ix);cost=0
    while remaining:
        # Generic deterministic min estimated bucket cardinality, not acquired mathematics.
        def key(i):
            m.pay('compact_order_candidate');m.pay('compact_order_scan',len(groups))
            u=set().union(*(s for s in groups if i in s));return size(ds,u),i
        _,v=min(key(i) for i in remaining);order.append(v)
        bucket=[s for s in groups if v in s];u=set().union(*bucket)
        cost+=size(ds,u)*max(1,len(bucket))
        groups=[s for s in groups if v not in s]+[u-{v}];remaining.remove(v)
    return tuple(order),cost
def contract_task(a,t,values,m):
    ranges,ds,ix,g,s=component(a,t)
    if values.kind!='tuple':fail('table vector')
    return B.req(a,'compact-contract',ranges,a.datum(ix),values)
def order(a,t,m):
    ranges,group,values=O.need(t,'task/compact-contract',3)
    ds=a.value(ranges);ix=a.value(group);sc=[a.value(v)[0] for v in values.args]
    o,cost=order_scopes(ds,ix,sc,m)
    if cost*5>m.cap-m.paid:fail('estimated contraction exceeds budget')
    return a.datum(o)
def product(p,q):return p[0]*q[0],p[1]*q[0]+q[1]*p[0]
def contraction(a,t,ord0,m):
    ranges,group,values=O.need(t,'task/compact-contract',3);ds=a.value(ranges);ix=a.value(group);ord0=a.value(ord0)
    if tuple(sorted(ord0))!=ix:fail('elimination order fails exact cover')
    tables=[]
    for v in values.args:
        sc,rs=a.value(v)
        if tuple(sorted(set(sc)))!=sc or not set(sc)<=set(ix) or len(rs)!=size(ds,sc):fail('table shape')
        if any(type(n)is not int or n<0 or type(s)is not int for n,s in rs):fail('foreign mass')
        tables.append((sc,dict(zip(rows(ds,sc),rs))))
    for i in ord0:
        use=[(j,sc,tab) for j,(sc,tab) in enumerate(tables) if i in sc]
        if not use:fail('uncovered coordinate')
        u=tuple(sorted(set().union(*(set(sc) for _,sc,_ in use))));rem=tuple(j for j in u if j!=i)
        m.pay('compact_bucket_rows',size(ds,u));out={r:(0,0) for r in rows(ds,rem)}
        for row in rows(ds,u):
            en=dict(zip(u,row));val=(1,0)
            for _,sc,tab in use:
                m.pay('compact_bucket_product');val=product(val,tab[tuple(en[k] for k in sc)])
            k=tuple(en[j] for j in rem);z=out[k];out[k]=(z[0]+val[0],z[1]+val[1])
        tables=[p for j,p in enumerate(tables) if not any(j==k for k,_,_ in use)]+[(rem,out)]
    result=(1,0)
    for sc,tb in tables:
        if sc:fail('uneliminated variable')
        m.pay('compact_terminal_product');result=product(result,tb[()])
    return result
def finish(a,t,values,m):
    p=(1,0)
    for v in values.args:m.pay('compact_component_fold');p=product(p,a.value(v))
    op=t.args[0].op
    return p[0] if op=='term/count' else p[1] if op=='term/total' else p[0]>0 if op=='term/exists' else p[0]==0
