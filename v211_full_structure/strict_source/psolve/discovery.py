"""V118 dependent proof paths + V190 shared demand agenda + V204 dispatch.

An agenda frame is only a local inference and its open premise references.
No whole-expression evaluator and no traversal of a mathematical carrier.
Proof-demand decomposition, exact solved/failed-obligation sharing, lazy
cost-stratified syntax construction and replay-checked acquired templates.
All scheduling, bounds and structural composition are supplied infrastructure.
"""
from dataclasses import dataclass
from . import base_objects as O,base_engine as B,proof_rules as Q,syntax_growth as G,program_learning as L,programs as P,learned_dispatch as V,structural_tasks as T
from .program_kernel import Invalid
from .residual_unified import Stop

@dataclass
class Frame:
    goal:object
    rules:tuple
    cursor:int=0
    specific_valid:bool=False
    fallback_done:bool=False
    witness_cursor:int=0
    tried_library:bool=False
    edge:object=None
    child:int=0
    proposals:object=None
    program_cursor:int=0
    program:object=None
    state:object=None
    dependency:object=None

class Discovery:
    def __init__(self,a,m,task,config):
        self.a,self.m,self.task,self.config=a,m,task,config
        self.root=O.need(T.frozen(a,task),'task/reduce',2)[0]
        self.growth=None
        self.learn=L.Programs(a,m,config['library_cap'])
        self.stack=[];self.memo={};self.failed=set()
        self.expansions=self.attempts=self.rejected=self.depth_limits=self.duplicates=0
        self.memo_hits=self.learned_hits=self.learned_rejected=self.solved=self.failed_count=0
        self.status='ready';self.certificate=None;self.active=None;self.events=[]
    @property
    def library(self):return self.a.seq(*self.learn.entries)
    @property
    def pool(self):return self.a.seq(*(self.growth.pool if self.growth else ()))
    @property
    def grammar_layers(self):return self.growth.stats() if self.growth else ()
    def log(self,event):self.events.append(event)
    def frame(self,g):
        m=self.m;m.pay('agenda_open')
        rs=[]
        for rule in Q.HEADS:
            if rule in ('elementary-replace','exists-intro'):continue
            head=Q.HEADS[rule]
            if isinstance(head,list) and head[0]!=g.op:continue
            try:Q.head_matches(self.a,rule,g)
            except Invalid:continue
            rs.append(rule)
        if len(self.stack)+len(self.memo)+len(self.failed)>=self.config['frontier_states']:raise Stop('obligation state cap')
        return Frame(g,tuple(rs))
    def initialize(self):
        self.growth=G.Growth(self.a,self.m,self.root,self.config['syntax_cost'],self.config['syntax_terms'])
        self.stack.append(self.frame(self.root));self.status='searching'
    def settle(self,p):
        a=self.a;m=self.m;f=self.stack.pop()
        self.memo[f.goal]=p;self.solved+=1;m.pay('agenda_settle')
        self.log(dict(status='obligation_solved',goal=a.pack(f.goal),paid=m.paid))
        if not self.stack:
            self.certificate=p;self.status='certificate_candidate';return
        for entry in self.learn.observe(p):
            self.log(dict(status='acquired_capability',entry=a.pack(entry),paid=m.paid))
        entry=self.growth.observe(p)
        if entry is not None:
            self.log(dict(status='acquired_grammar_definition',entry=a.pack(entry),paid=m.paid))
    def abandon(self,reason):
        f=self.stack.pop();self.failed.add(f.goal);self.failed_count+=1
        self.log(dict(status='obligation_unresolved',goal=self.a.pack(f.goal),reason=reason,paid=self.m.paid))
        if not self.stack:self.status='unresolved'
    def try_rule(self,f,rule,payload):
        a=self.a;m=self.m;m.pay('proof_candidate');self.attempts+=1
        event=dict(attempt=self.attempts,expansion=self.expansions,goal=a.pack(f.goal),rule=rule,payload=a.pack(a.seq(*payload)))
        try:needs=Q.checked_premises(a,m,f.goal,rule,payload)
        except Invalid as e:
            self.rejected+=1;event.update(status='rejected',reason=str(e),paid=m.paid);self.log(event);return False
        f.edge=a.call('agenda/edge',a.symbol(rule),a.seq(*payload),a.seq(*needs));f.child=0
        event.update(status='admitted',paid=m.paid);self.log(event);return True
    def step(self):
        a=self.a;m=self.m;f=self.stack[-1]
        # V190 shared solved obligations; V204 checked dependency-ready premise
        # requests. A failed request is a bounded search outcome, never a
        # mathematical assertion of falsity.
        if f.edge is not None:
            rule,payload,needs=O.need(f.edge,'agenda/edge',3)
            if f.child==len(needs.args):
                p=Q.proof(a,f.goal,rule.atom,payload.args,tuple(self.memo[x] for x in needs.args))
                self.settle(p);return
            child=needs.args[f.child];m.pay('agenda_need')
            if child in self.memo:
                self.memo_hits+=1;f.child+=1;return
            if child in self.failed:
                self.duplicates+=1;f.edge=None;f.child=0;return
            if len(self.stack)>=self.config['proof_steps'] or any(q.goal is child for q in self.stack):
                self.depth_limits+=1;self.log(dict(status='dependency_cutoff',goal=a.pack(child),paid=m.paid))
                f.edge=None;f.child=0;return
            self.stack.append(self.frame(child));return
        if not f.tried_library:
            if self.program_step(f):return
        # Fixed generic ordering: specific logical introduction heads before
        # catch-all elementary congruence. Keep all specific alternatives.
        if f.cursor<len(f.rules):
            rule=f.rules[f.cursor];f.cursor+=1
            if self.try_rule(f,rule,()):f.specific_valid=True
            return
        if f.goal.op=='term/exists':
            # V178 progressive compositional syntax; no mathematical carrier
            # read and no evaluation or semantic pruning in the generator.
            w=self.growth.get(f.witness_cursor)
            if w is None:self.abandon('bounded syntax grammar exhausted');return
            f.witness_cursor+=1
            for event in self.growth.events:self.log(event)
            self.growth.events.clear()
            self.try_rule(f,'exists-intro',(w,));return
        if f.specific_valid:
            self.abandon('specific proof alternatives unresolved');return
        if not f.fallback_done:
            f.fallback_done=True
            # Canonical generic proof-site scheduling: one admitted local
            # equality-congruence step per goal, avoiding permutations of
            # redex order. Every chosen reduction is an explicit checked
            # step, and its resulting proposition is a child obligation.
            for rule,payload in Q.propose(a,m,f.goal,()):
                if rule!='elementary-replace':continue
                if self.try_rule(f,rule,payload):return
        self.abandon('local proof alternatives unresolved')
    def program_step(self,f):
        a=self.a;m=self.m;dispatch=self.learn.dispatch
        if f.proposals is None:f.proposals=a.seq(*self.learn.candidates(f.goal))
        if f.program is None:
            if f.program_cursor>=len(f.proposals.args):
                f.tried_library=True;return False
            f.program=f.proposals.args[f.program_cursor];f.program_cursor+=1
            f.state=dispatch.start(f.goal,f.program)
            if f.state is None:f.program=None
            return True
        def drop(reason):
            self.learn.record(f.program,False);self.learned_rejected+=1
            self.log(dict(status='acquired_program_rejected',name=f.program.args[0].atom,reason=str(reason),paid=m.paid))
            f.program=f.state=f.dependency=None
        try:
            if f.dependency is not None:
                child=f.dependency.args[2]
                if child in self.memo:
                    self.memo_hits+=1;action,value=dispatch.fulfill(f.dependency,self.memo[child])
                    f.dependency=None
                elif child in self.failed:
                    drop('unresolved dependency');return True
                elif len(self.stack)>=self.config['proof_steps'] or any(q.goal is child for q in self.stack):
                    self.depth_limits+=1;drop('dependency cutoff');return True
                else:
                    self.log(dict(status='acquired_program_request',name=f.program.args[0].atom,goal=a.pack(child),paid=m.paid))
                    self.stack.append(self.frame(child));return True
            else:action,value=dispatch.advance(f.state)
            if action=='request':f.dependency=value;return True
            if action=='continue':f.state=value;return True
            if action!='done' or O.need(value,'proof/step',4)[0] is not f.goal:raise Invalid('acquired goal mismatch')
            n=P.checked(a,m,value)
            portfolio=self.learn.record(f.program,True);self.learned_hits+=1
            self.log(dict(status='portfolio_validation',report=portfolio,paid=m.paid))
            self.log(dict(status='acquired_program_replayed',name=f.program.args[0].atom,proof=a.pack(value),program_steps=n,paid=m.paid))
            self.settle(value);return True
        except (Invalid,V.Mismatch,V.Unbound) as e:
            drop(e);return True
    def expand(self):
        if self.status!='searching':return
        self.m.pay('agenda_step');self.expansions+=1;self.active=self.stack[-1].goal
        self.step();self.active=None
    def snapshot(self):
        if self.active is not None:raise Invalid('not a safe agenda boundary')
        a=self.a
        def row(f):
            fields=(f.edge,f.proposals,f.program,f.state,f.dependency)
            return a.call('agenda/frame',f.goal,a.datum(f.rules),a.datum((f.cursor,f.specific_valid,f.fallback_done,f.witness_cursor,f.tried_library,f.child,f.program_cursor)),*(x if x is not None else a.atom(None) for x in fields))
        return a.pack(a.call('search/structural-snapshot',self.task,self.root,
                      self.growth.snapshot(),self.learn.snapshot(),
                      a.seq(*(row(f) for f in self.stack)),
                      a.seq(*(a.seq(g,p) for g,p in self.memo.items())),
                      a.seq(*sorted(self.failed,key=lambda x:repr(a.pack(x)))),
                      a.datum(self.stats()),self.certificate if self.certificate is not None else a.atom(None),a.cache_state()))
    @classmethod
    def restore(cls,a,m,task,config,wire):
        s=a.unpack(wire)
        t,root,growth,library,stack,memo,failed,statistics,cert,cache=O.need(s,'search/structural-snapshot',10)
        if t is not task:raise Invalid('foreign structural checkpoint')
        obj=cls.__new__(cls);obj.a,obj.m,obj.task,obj.config=a,m,task,config;obj.root=root
        obj.growth=G.Growth.restore(a,m,root,config['syntax_cost'],config['syntax_terms'],growth)
        obj.learn=L.Programs.restore(a,m,config['library_cap'],library)
        obj.stack=[]
        for z in stack.args:
            g,rs,data,edge,plans,program,state,dep=O.need(z,'agenda/frame',8);cx,sv,fd,wc,tl,ch,pc=a.value(data)
            edge,plans,program,state,dep=(None if v is a.atom(None) else v for v in (edge,plans,program,state,dep))
            obj.stack.append(Frame(g,a.value(rs),cx,sv,fd,wc,tl,edge,ch,plans,pc,program,state,dep))
        obj.memo={e.args[0]:e.args[1] for e in memo.args};obj.failed=set(failed.args)
        d=a.value(statistics)
        obj.expansions=d['expansions'];obj.attempts=d['attempts'];obj.rejected=d['rejected'];obj.depth_limits=d['depth_limits'];obj.duplicates=d['duplicates']
        obj.memo_hits=d['memo_hits'];obj.learned_hits=d['learned_hits'];obj.learned_rejected=d['learned_rejected'];obj.solved=d['solved'];obj.failed_count=d['failed_count']
        obj.status=d['status'];obj.certificate=None if cert is a.atom(None) else cert;obj.active=None;obj.events=[]
        if obj.status not in ('searching','certificate_candidate','unresolved'):raise Invalid('unresumable status')
        a.restore_cache(cache)
        return obj
    def stats(self):
        return dict(expansions=self.expansions,attempts=self.attempts,rejected=self.rejected,depth_limits=self.depth_limits,
                    duplicates=self.duplicates,memo_hits=self.memo_hits,learned_hits=self.learned_hits,learned_rejected=self.learned_rejected,
                    solved=self.solved,failed_count=self.failed_count,grammar_layers=self.grammar_layers,status=self.status,
                    frontier=len(self.stack),retained_obligation_states=len(self.stack)+len(self.memo)+len(self.failed),derived_library_size=len(self.learn.entries),grammar_definitions=len(self.growth.defs) if self.growth else 0,grammar_invocations=sum(self.growth.used.values()) if self.growth else 0)
