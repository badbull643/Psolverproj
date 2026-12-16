"""V118 dependent-action-path breadth-first proof search, adapted to explicit
persistent frontier state in the V192 B object arena.

This search enumerates proof-rule applications and syntax program expressions,
not mathematical objects in their domains. One step proposes one elementary
inference. Neither the search nor the proof checker calls a mathematical
expression evaluator. The state stores open obligations and checked decisions.
"""
from collections import deque
from . import base_objects as O, base_engine as B, proof_rules as Q, syntax_growth as G
from .program_kernel import Invalid
from .residual_unified import Stop

class Discovery:
    def __init__(self,a,m,task,config):
        self.a,self.m,self.task,self.config=a,m,task,config
        x,p=O.need(task,'task/evaluate',2)
        self.root=B.freeze_params(a,x,a.value(p))
        self.library=a.seq() # no initial or silently restored mathematical capabilities
        self.queue=deque();self.seen={};self.active=None
        self.expansions=0;self.attempts=0;self.rejected=0;self.duplicates=0
        self.depth_limits=0;self.grammar_layers=()
        self.status='ready';self.certificate=None;self.pool=a.seq()
        self.events=[]
    def initialize(self):
        if self.status!='ready':raise Invalid('initialization state')
        self.pool,self.grammar_layers=G.grow(self.a,self.m,self.root,self.config['syntax_cost'],self.config['syntax_terms'])
        a=self.a
        pending=a.seq(a.call('search/obligation',a.datum(()),self.root))
        self.queue.append(a.call('search/state',pending,a.seq()))
        self.seen[pending]=True;self.status='searching'
    def log(self,event):
        self.events.append(event)
    def expand(self):
        if self.status!='searching':return
        a=self.a;m=self.m
        if not self.queue and self.active is None:
            self.status='unresolved';return
        if self.active is None:
            m.pay('frontier_pop')
            self.active=self.queue.popleft();self.expansions+=1
        pending,decisions=O.need(self.active,'search/state',2)
        if not pending.args:
            self.certificate=self.assemble(decisions)
            self.active=None;self.status='certificate_candidate';return
        if len(decisions.args)>=self.config['proof_steps']:
            self.depth_limits+=1;self.active=None;return
        path,goal=O.need(pending.args[0],'search/obligation',2)
        addr=a.value(path);remaining=pending.args[1:]
        # Complete one expansion at a time. Pauses are only at expansion
        # boundaries. A cap/crash mid-expansion is a terminal interrupted
        # attempt, never advertised as an exactly resumable state.
        for rule,payload in Q.propose(a,m,goal,self.pool.args):
            m.pay('proof_candidate');self.attempts+=1
            event=dict(attempt=self.attempts,expansion=self.expansions,
                       goal=a.pack(goal),rule=rule,payload=a.pack(a.seq(*payload)))
            try:
                needs=Q.checked_premises(a,m,goal,rule,payload)
            except Invalid as e:
                self.rejected+=1;event.update(status='rejected',reason=str(e),paid=m.paid);self.log(event);continue
            todo=a.seq(*(a.call('search/obligation',a.datum(addr+(i,)),g) for i,g in enumerate(needs)),*remaining)
            if todo in self.seen:
                self.duplicates+=1;event.update(status='duplicate',paid=m.paid);self.log(event);continue
            if len(self.queue)>=self.config['frontier_states']:
                event.update(status='frontier_cap',paid=m.paid);self.log(event);raise Stop('frontier state cap')
            self.seen[todo]=True
            decision=a.call('search/decision',path,goal,a.symbol(rule),a.seq(*payload),a.atom(len(needs)))
            self.queue.append(a.call('search/state',todo,a.seq(*decisions.args,decision)))
            event.update(status='admitted',paid=m.paid);self.log(event)
        self.active=None
    def assemble(self,decisions):
        a=self.a;mapping={}
        for d in decisions.args:
            path,g,r,p,n=O.need(d,'search/decision',5)
            k=a.value(path)
            if k in mapping:raise Invalid('duplicate proof address')
            mapping[k]=(g,r,p,n.atom)
        def build(k):
            g,r,p,n=mapping.pop(k)
            return Q.proof(a,g,r.atom,p.args,tuple(build(k+(i,)) for i in range(n)))
        p=build(())
        if mapping:raise Invalid('unused proof decisions')
        return p
    def snapshot(self):
        if self.active is not None:raise Invalid('not a safe frontier boundary')
        a=self.a
        # Every live object is addressed by one canonical portable DAG.
        return a.pack(a.call('search/snapshot',self.task,self.root,self.library,self.pool,
            a.seq(*self.queue),a.seq(*self.seen),a.datum(self.stats()),
            self.certificate if self.certificate is not None else a.atom(None)))
    @classmethod
    def restore(cls,a,m,task,config,wire):
        snap=a.unpack(wire)
        t,root,library,pool,queue,seen,statistics,certificate=O.need(snap,'search/snapshot',8)
        if t is not task or library.kind!='tuple' or library.args:raise Invalid('foreign/seeded checkpoint')
        self=cls.__new__(cls);self.a,self.m,self.task,self.config=a,m,task,config
        self.root=root;self.library=library;self.pool=pool;self.queue=deque(queue.args)
        self.seen=dict.fromkeys(seen.args,True);self.active=None;self.events=[]
        s=a.value(statistics)
        self.expansions=s['expansions'];self.attempts=s['attempts'];self.rejected=s['rejected']
        self.duplicates=s['duplicates'];self.depth_limits=s['depth_limits']
        self.grammar_layers=s['grammar_layers'];self.status=s['status']
        self.certificate=None if certificate is a.atom(None) else certificate
        if self.status not in ('searching','certificate_candidate','unresolved'):raise Invalid('unresumable status')
        return self
    def stats(self):
        return dict(expansions=self.expansions,attempts=self.attempts,rejected=self.rejected,
                    duplicates=self.duplicates,depth_limits=self.depth_limits,
                    grammar_layers=self.grammar_layers,status=self.status,frontier=len(self.queue),
                    retained_obligation_states=len(self.seen),derived_library_size=len(self.library.args))
