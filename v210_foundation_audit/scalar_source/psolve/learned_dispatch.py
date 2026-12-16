"""V204 goal-directed B capability interpreter.

Rule heads, premises, proof templates, bindings and residual continuations
are B objects. Native iterators/hash maps are implementation indexes; the
interpreter has no mathematical task-kind switch or method-name reflection.
All outputs are proposals, never checker authority.
"""
from . import base_engine as B,base_objects as O,residual_unified as U
Invalid=B.Invalid
class Unbound(Exception):pass
class Mismatch(Exception):pass

def expr(a,wire):
    if isinstance(wire,str) and wire.startswith('$'):
        if len(wire)<2:raise Invalid('empty variable')
        return a.call('logic/var',a.symbol(wire[1:]))
    if isinstance(wire,list):
        if not wire or type(wire[0]) is not str:raise Invalid('expression shape')
        return a.call('logic/app',a.symbol(wire[0]),a.seq(*(expr(a,x) for x in wire[1:])))
    return a.call('logic/literal',a.datum(wire))

def compile_rules(a,rows,reverse=False):
    out=[]
    for row in rows:
        if set(row)!= {'name','head','premises','result'}:raise Invalid('rule fields')
        gs=[]
        for g in row['premises']:
            if g[0]=='host' and len(g)==4:
                gs.append(a.call('goal/host',a.symbol(g[1]),a.seq(*(expr(a,x) for x in g[2])),expr(a,g[3])))
            elif g[0]=='request' and len(g)==4:
                gs.append(a.call('goal/request',*(expr(a,x) for x in g[1:])))
            else:raise Invalid('premise shape')
        if reverse and row['name'].startswith('compose-'):gs.reverse()
        out.append(a.call('definition/capability',a.symbol(row['name']),expr(a,row['head']),a.seq(*gs),expr(a,row['result'])))
    if len({q.args[0] for q in out})!=len(out):raise Invalid('duplicate capability name')
    return a.seq(*out)

def lookup(env,symbol):
    while env.op=='logic/bind':
        prev,k,v=env.args
        if k is symbol:return v
        env=prev
    raise Unbound(symbol.atom)

def match(a,pattern,value,env):
    a.pay('dispatch_unify')
    if pattern.op=='logic/var':
        k,=pattern.args
        try:
            if lookup(env,k) is not value:raise Mismatch()
            return env
        except Unbound:return a.call('logic/bind',env,k,value)
    if pattern.op=='logic/literal':
        if pattern.args[0] is not value:raise Mismatch()
        return env
    if pattern.op!='logic/app':raise Invalid('pattern operation')
    symbol,children=pattern.args
    if value.op!=symbol.atom or len(value.args)!=len(children.args):raise Mismatch()
    for p,v in zip(children.args,value.args):env=match(a,p,v,env)
    return env

def bound(pattern,env):
    if pattern.op=='logic/var':
        try:lookup(env,pattern.args[0]);return True
        except Unbound:return False
    if pattern.op=='logic/literal':return True
    if pattern.op=='logic/app':return all(bound(x,env) for x in pattern.args[1].args)
    if pattern.op=='logic/project':return bound(pattern.args[0],env)
    if pattern.op=='logic/tuple':return all(bound(x,env) for x in pattern.args)
    raise Invalid('expression operation')

def evaluate(a,p,env):
    a.pay('dispatch_expression')
    if p.op=='logic/var':return lookup(env,p.args[0])
    if p.op=='logic/literal':return p.args[0]
    if p.op=='logic/app':return a.call(p.args[0].atom,*(evaluate(a,x,env) for x in p.args[1].args))
    if p.op=='logic/tuple':return a.seq(*(evaluate(a,x,env) for x in p.args))
    if p.op=='logic/project':
        x=evaluate(a,p.args[0],env)
        for j in p.args[1].args:
            a.pay('dispatch_projection');i=j.atom
            if type(i) is not int or not 0<=i<len(x.args):raise Invalid('projection path')
            x=x.args[i]
        return x
    raise Invalid('expression operation')

class Dispatch:
    def __init__(self,en,rows,primitives,reverse=False):
        self.en=en;self.a=en.a;self.primitives=primitives
        self.catalogue=self.a.seq(*(self.a.unpack(row['wire']) for row in rows))
        for row,r in zip(rows,self.catalogue.args):
            name,head,goals,result=O.need(r,'definition/capability',4)
            if name.kind!='symbol' or name.atom!=row['name'] or goals.kind!='tuple':raise Invalid('foreign learned capability')
        if len(set(x.args[0] for x in self.catalogue.args))!=len(self.catalogue.args):raise Invalid('duplicate learned capability')
        self.index={};self.stats=en.dispatch_stats;self.samples=[];self.sample_keys=set()
        for r in self.catalogue.args:
            _,head,_,_=r.args
            key=head.args[0].atom if head.op=='logic/app' else None
            self.index.setdefault(key,[]).append(r)
        self.empty=self.a.call('logic/empty')
        self.taskvar=expr(self.a,'$task')
    def candidates(self,t):
        a=self.a
        for r in self.index.get(t.op,[])+self.index.get(None,[]):
            a.pay('dispatch_capability_match')
            name,head,goals,result=r.args
            try:env=match(a,head,t,match(a,self.taskvar,t,self.empty))
            except Mismatch:continue
            self.stats['matched']+=1
            yield r,a.call('search/continuation',t,r,goals,env)
    def ready(self,g,env):
        if g.op=='goal/host':return all(bound(x,env) for x in g.args[1].args)
        if g.op in ('goal/request','goal/request-all'):return bound(g.args[0],env)
        raise Invalid('premise operation')
    def advance(self,state):
        a=self.a;en=self.en;t,r,goals,env=O.need(state,'search/continuation',4)
        self.stats['continuations']+=1;a.pay('dispatch_continuation')
        key=(r,len(goals.args),'continuation')
        if key not in self.sample_keys and len(self.samples)<64:self.samples.append(state);self.sample_keys.add(key)
        if not goals.args:
            try:w=evaluate(a,r.args[3],env)
            except Unbound as ex:raise Invalid('unbound proof template') from ex
            self.stats['completed']+=1
            yield w;return
        # Only dependency-ready premises can run. Declared order is merely
        # a tie-break, not a prescribed call sequence. A reversed ordering
        # ablation uses exactly the same interpreter and premise graph.
        index=next((i for i,g in enumerate(goals.args) if self.ready(g,env)),None)
        if index is None:
            self.stats['deadlocked']+=1;return
        g=goals.args[index];remain=a.seq(*(goals.args[:index]+goals.args[index+1:]))
        try:
            if g.op=='goal/host':
                op,args,pattern=g.args
                if op.atom not in self.primitives:
                    self.stats['blocked_host:'+op.atom]+=1;a.pay('dispatch_blocked_host')
                    raise Invalid('undeclared host primitive')
                self.stats['host:'+op.atom]+=1;a.pay('dispatch_host')
                values=[evaluate(a,x,env) for x in args.args]
                for value in self.primitives[op.atom](*values):
                    a.pay('dispatch_candidate')
                    try:new=match(a,pattern,value,env)
                    except Mismatch:self.stats['pattern_rejected']+=1;continue
                    yield from self.advance(a.call('search/continuation',t,r,remain,new))
            elif g.op=='goal/request-all':
                arg,pv,pw=g.args;tasks=evaluate(a,arg,env)
                if tasks.kind!='tuple':raise Invalid('request vector')
                results=[]
                for child in tasks.args:
                    a.pay('request_vector_child')
                    self.stats['request']+=1;results.append(en.subtask(child))
                vs=a.seq(*(v for v,w in results));ws=a.seq(*(w for v,w in results))
                try:new=match(a,pw,ws,match(a,pv,vs,env))
                except Mismatch:self.stats['pattern_rejected']+=1;return
                yield from self.advance(a.call('search/continuation',t,r,remain,new))
            else:
                arg,pv,pw=g.args;child=evaluate(a,arg,env)
                self.stats['request']+=1
                link=a.call('search/dependency',state,child)
                key=(r,len(goals.args),'dependency')
                if key not in self.sample_keys and len(self.samples)<64:self.samples.append(link);self.sample_keys.add(key)
                v,w=en.subtask(child)
                try:new=match(a,pw,w,match(a,pv,v,env))
                except Mismatch:self.stats['pattern_rejected']+=1;return
                yield from self.advance(a.call('search/continuation',t,r,remain,new))
        except B.REJECT:
            self.stats['premise_rejected']+=1
            return
