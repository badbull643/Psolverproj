"""Checked induction of named, structurally descending B continuations.

V208 trace induction + V204 dependency-ready dispatch, with V204's
descending-call boundary restricted to proper syntax subobjects. No
mathematical recurrence, native solver, or size-of-domain test is supplied.
"""
import hashlib,json
from . import base_objects as O, scoped_proof as C, programs as P
from . import learned_dispatch as V, induce_core as I, program_learning as L
from .program_kernel import Invalid

MAX_NAMES=4
MAX_EXAMPLES=16
MAX_OFFERS=4
MAX_NODES=128
MAX_STEPS=24
PROBE_CREDIT=512
ERRORS=(Invalid,V.Mismatch,V.Unbound,I.CannotInduce,AssertionError)

def proper(a,parent,child):
    todo=list(parent.args);seen=set()
    while todo:
        a.pay('recursive_subobject')
        q=todo.pop()
        if q is child:return True
        if q in seen:continue
        seen.add(q)
        if len(seen)>MAX_NODES:return False
        if q.kind=='apply' and q.op.startswith('term/') and q.op!='term/const':
            todo.extend(q.args)
    return False

def key(a,learner,p,i):
    g,r,path,children=learner.control(p)
    if not 0<=i<len(children.args):raise Invalid('recursive slot')
    cg,cr,cp,cc=learner.control(children.args[i])
    if (cg.op,cr,cp,len(cc.args))!=(g.op,r,path,len(children.args)) or not proper(a,g,cg):
        raise Invalid('no repeated descending interface')
    return a.seq(a.symbol(g.op),r,path,a.atom(len(children.args)),a.atom(i))

def source(a,record,memo):
    t,v,p=O.need(record,'task/result',3)
    if t.op!='task/prove' or v is not a.atom(True) or memo.get(t) is not record or C.goal_context(a,t)!=(p.args[0],C.empty(a)):
        raise Invalid('recursive source not checked')
    stack=[p];n=0
    while stack:
        a.pay('recursive_source_node');q=stack.pop();n+=1
        if n>MAX_NODES:raise Invalid('recursive source cap')
        stack.extend(O.need(q,'proof/step',4)[3].args)
    return p

def derive(a,m,learner,r0,r1,i,memo):
    p0,p1=(source(a,r,memo) for r in (r0,r1))
    if p0 is p1 or proper(a,p0.args[0],p1.args[0]) or proper(a,p1.args[0],p0.args[0]):
        raise Invalid('recursive sources not independent')
    if key(a,learner,p0,i) is not key(a,learner,p1,i):raise Invalid('recursive control mismatch')
    episodes=[];controls=None
    for p in (p0,p0.args[3].args[i],p1,p1.args[3].args[i]):
        e,c=learner.cut(p)
        if controls is not None and controls!=c:raise Invalid('recursive control mismatch')
        controls=c;episodes.append(e.args)
    cap=I.Infer(a,tuple(episodes),controls).rule()
    for e in episodes:I.rehearse(a,cap,e)
    for p in (p0,p1):P.checked(a,m,p)
    body=a.call('recursive/body',cap,a.atom(i))
    name=a.symbol('recursive-'+hashlib.sha256(json.dumps(a.pack(body),sort_keys=True).encode()).hexdigest())
    return a.call('definition/recursive-origin',name,cap,a.atom(i),a.seq(r0,r1))

def entry_parts(a,e):
    name,cap,slot,rows=O.need(e,'definition/recursive-origin',4)
    _,head,goals,_=O.need(cap,'definition/capability',4)
    if name.kind!='symbol' or type(slot.atom) is not int or not 0<=slot.atom<8 or rows.kind!='tuple' or len(rows.args)!=2:
        raise Invalid('recursive definition shape')
    if len(goals.args)!=2 or goals.args[0].op!='goal/host' or goals.args[1].op!='goal/request-all':
        raise Invalid('recursive interface not a single local vector')
    return name,cap,slot.atom,rows

def parts(a,t):
    anchor,e=O.need(t,'task/recursive-call',2)
    g,c=C.goal_context(a,anchor)
    if anchor.op!='task/prove' or c is not C.empty(a):raise Invalid('recursive call scope')
    entry_parts(a,e)
    return g,e

def call(a,anchor,e):
    t=a.call('task/recursive-call',anchor,e);parts(a,t);return t

def route(a,t,dep):
    goal,e=parts(a,t);_,cap,i,_=entry_parts(a,e)
    st,request,child,vs,ws,vector=O.need(dep,'search/dependency',6)
    if st.args[:2]!=(goal,cap) or request.op!='goal/request-all' or len(vs.args)!=len(ws.args) or len(ws.args)>=len(vector.args) or vector.args[len(ws.args)] is not child:
        raise Invalid('recursive dependency binding')
    anchor=C.task(a,child)
    if len(ws.args)==i and proper(a,goal,child) and V.compatible(a,cap.args[1],child):
        return call(a,anchor,e)
    return anchor

def allowed_parent(a,parent,t):
    g,e=parts(a,t)
    if parent is t.args[0]:return True
    if parent is None or parent.op!='task/recursive-call':return False
    pg,pe=parts(a,parent)
    return pe is e and proper(a,pg,g)

def proof_from(a,t,r,memo):
    if memo.get(t) is not r:raise Invalid('foreign recursive dependency record')
    _,v,p=O.need(r,'task/result',3)
    if t.op=='task/recursive-call':
        anchor,rows,proof=O.need(p,'evidence/recursive-call',3)
        if anchor is not t or v is not a.call('result/checked-recursive-call',proof):raise Invalid('recursive result type')
        g,_=parts(a,t)
    else:
        if t.op!='task/prove' or v is not C.result_value(a,t):raise Invalid('recursive base result')
        g,_=C.goal_context(a,t);proof=p
    if O.need(proof,'proof/step',4)[0] is not g:raise Invalid('recursive result goal')
    return proof

def replay(a,m,t,records,memo):
    """Reconstruct the exact execution prefix; stop only at an unpaid request."""
    g,e=parts(a,t);d=V.Dispatch(a,m);state=d.start(g,e.args[1])
    if state is None:raise Invalid('recursive head mismatch')
    index=0;dep=a.atom(None)
    for _ in range(MAX_STEPS):
        if dep is not a.atom(None):
            q=route(a,t,dep)
            if index==len(records):return state,dep,None
            proof=proof_from(a,q,records[index],memo);index+=1
            action,value=d.fulfill(dep,proof)
        else:action,value=d.advance(state)
        if action=='request':dep=value
        elif action=='continue':state=value;dep=a.atom(None)
        elif action=='done':
            if index!=len(records) or O.need(value,'proof/step',4)[0] is not g:raise Invalid('recursive result mismatch')
            return state,a.atom(None),value
        else:raise Invalid('recursive action')
    raise Invalid('recursive transition cap')

def validate_prefix(a,t,state,dep,rows,memo):
    g,e=parts(a,t);d=V.Dispatch(a,a);none=a.atom(None)
    st=d.start(g,e.args[1]);dp=none;i=0
    if st is None:raise Invalid('checkpoint recursive head')
    for _ in range(MAX_STEPS):
        if st is state and dp is dep and i==len(rows):return
        if dp is not none:
            if i==len(rows):break
            q=route(a,t,dp);proof=proof_from(a,q,rows[i],memo);i+=1
            action,value=d.fulfill(dp,proof)
        else:action,value=d.advance(st)
        if action=='request':dp=value
        elif action=='continue':st=value;dp=none
        else:break
    raise Invalid('checkpoint recursive prefix mismatch')

def binding(a,m,t,evidence,memo):
    bound,rows,p=O.need(evidence,'evidence/recursive-call',3)
    if bound is not t or rows.kind!='tuple' or len(rows.args)>8:raise Invalid('recursive evidence binding')
    _,_,out=replay(a,m,t,rows.args,memo)
    if out is not p:raise Invalid('recursive replay differs')
    P.checked(a,m,p)
    return a.call('result/checked-recursive-call',p)

class Book:
    def __init__(self,a,m):
        self.a,self.m=a,m;self.entries={};self.examples={};self.offers=[];self.successes=[];self.failures=[]
    def observe(self,record,memo,learner):
        a=self.a;m=self.m
        if len(self.entries)>=MAX_NAMES:return None
        # Cheap structural gate before inspecting a proof tree.
        p=record.args[2]
        try:g,r,path,children=learner.control(p)
        except Invalid:return None
        for i in range(min(len(children.args),8)):
            try:k=key(a,learner,p,i)
            except Invalid:continue
            if k in self.entries:continue
            try:
                source(a,record,memo)
                if k not in self.examples:
                    if len(self.examples)<MAX_EXAMPLES:self.examples[k]=record
                    continue
                old=self.examples[k]
                e=derive(a,m,learner,old,record,i,memo)
                entry_parts(a,e)
            except ERRORS:continue
            self.entries[k]=e
            return e
        return None
    def offer(self,t):
        a=self.a
        if not self.entries or len(self.offers)>=MAX_OFFERS or t.op!='task/prove':return None
        g,c=C.goal_context(a,t)
        if c is not C.empty(a):return None
        for e in self.entries.values():
            _,cap,_,rows=entry_parts(a,e)
            if not V.compatible(a,cap.args[1],g):continue
            if any(r.args[0] is t for r in rows.args):continue
            # Only offer if another matching proper subobject exists. This
            # is a syntactic applicability filter, not a proof of success.
            if not any(V.compatible(a,cap.args[1],u) for u in g.args if u.kind=='apply'):continue
            q=call(a,t,e)
            if q not in self.offers:self.offers.append(q);return q
        return None
    def snapshot(self):
        a=self.a
        return a.call('recursive/book',a.seq(*(a.seq(k,e) for k,e in self.entries.items())),
                      a.seq(*(a.seq(k,r) for k,r in self.examples.items())),
                      a.seq(*self.offers),a.seq(*self.successes),a.seq(*self.failures))
    @classmethod
    def restore(cls,a,m,wire,memo):
        o=cls(a,m);entries,examples,offers,successes,failures=O.need(wire,'recursive/book',5)
        if any(x.kind!='tuple' for x in (entries,examples,offers,successes,failures)) or len(entries.args)>MAX_NAMES or len(examples.args)>MAX_EXAMPLES or len(offers.args)>MAX_OFFERS:
            raise Invalid('recursive book cap')
        learner=L.Programs(a,a,0) if examples.args or entries.args else None
        try:
            for row in examples.args:
                k,r=row.args
                if k in o.examples or key(a,learner,source(a,r,memo),k.args[-1].atom) is not k:raise Invalid('recursive example binding')
                o.examples[k]=r
            for row in entries.args:
                k,e=row.args
                _,_,i,rs=entry_parts(a,e)
                if k in o.entries or o.examples.get(k) is not rs.args[0] or key(a,learner,source(a,rs.args[0],memo),i) is not k or derive(a,a,learner,*rs.args,i,memo) is not e:
                    raise Invalid('recursive origin mismatch')
                o.entries[k]=e
        except (V.Mismatch,V.Unbound,I.CannotInduce,AssertionError) as ex:raise Invalid('recursive origin replay') from ex
        o.offers=list(offers.args);o.successes=list(successes.args);o.failures=list(failures.args)
        if len(set(o.offers))!=len(o.offers) or len(set(o.successes+o.failures))!=len(o.successes+o.failures):
            raise Invalid('duplicate recursive offers/outcomes')
        for q in o.offers:
            if parts(a,q)[1] not in o.entries.values():raise Invalid('unadmitted recursive offer')
        if any(q not in o.offers or q not in memo or q.args[0] not in memo or not any(r.args[0].op=='task/recursive-call' for r in memo[q].args[2].args[1].args) or proof_from(a,q,memo[q],memo) is not memo[q.args[0]].args[2] for q in o.successes) or any(q not in o.offers for q in o.failures):
            raise Invalid('recursive outcome binding')
        return o
