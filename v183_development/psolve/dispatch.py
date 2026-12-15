"""V132: conservative context-sensitive predispatch for the checked agenda.

These are necessary conditions for V130's syntactic search, NOT inference
rules. There is no speculative fact insertion. Features ignore hole equality,
types and any structure below a fixed depth. Support joins are fail-open on
their own finite budget. The original compiler and kernel remain authoritative.
"""
from collections import defaultdict
import json
from . import reasoning as R,terms as T,definitions as D,spaces as S

DEPTH=4
META='agenda_meta'

def features(t,path=()):
    """Rigid path tokens; a metavariable introduces no constraints below it."""
    if len(path)>DEPTH:return
    if isinstance(t,T.Node):
        if t.op==META:return
        yield path,('node',t.op,len(t.args))
        for i,a in enumerate(t.args):yield from features(a,path+(i,))
    else:
        yield path,('literal',D.canonical(R.encode(t)))

class Index:
    """Inverted bitset index. Missing positions are unrestricted, not failures."""
    def __init__(self,stats):
        self.stats=stats;self.all=0;self.paths=defaultdict(int);self.tokens=defaultdict(int);self.generation=0
    def add(self,i,t):
        self.generation+=1
        bit=1<<i;self.all|=bit
        for p,v in features(t):
            self.paths[p]|=bit;self.tokens[p,v]|=bit
            self.stats['indexed_features']+=1
    def match(self,t):
        mask=self.all
        for p,v in features(t):
            self.stats['index_lookups']+=1
            mask &= ~(self.paths.get(p,0)&~self.tokens.get((p,v),0))
            if not mask:break
        return mask
    @staticmethod
    def ids(mask):
        while mask:
            bit=mask&-mask;yield bit.bit_length()-1;mask^=bit

def counters():
    return dict(indexed_features=0,index_lookups=0,fact_skips=0,output_skips=0,
                unreachable_definitions=0,unreachable_outputs=0,closure_checks=0,
                static_pruned_definitions=0,static_pruned_outputs=0,
                guard_checks=0,guard_trials=0,guard_pruned=0,guard_fallbacks=0,
                guard_index_lookups=0,guard_cache_hits=0)

class Dispatcher:
    def __init__(self,agenda,rename,unify,resolve):
        self.a=agenda;self.rename=rename;self.unify=unify;self.resolve=resolve
        self.stats=counters();self.facts=defaultdict(lambda:Index(self.stats));self.outputs={}
        self.guard_cache={};self.guard_budget=agenda.limits.trials
        # Leaf catalogue has finished. All later archive additions come from
        # direct checker or certified definition traces, including *internal*
        # instructions (not merely the advertised return tags).
        self.initial_tags=set(tag for tag,ids in agenda.idx.items() if ids)
        direct=set(D.COMPARISONS) if agenda.grammar.plan_direct else set()
        reachable=self.initial_tags|direct;dynamic=set(direct);active=set()
        pending={}
        for rows in agenda.by_output.values():
            for q,c,_,_ in rows:
                if q.name in pending:continue
                trace=R.decode(json.loads(q.certificate)['symbolic_trace'])
                pending[q.name]=({p.op for p in c.inputs},{p.op for p in trace[len(c.inputs):]}|{p.op for p in c.outputs})
        while pending:
            ready=[]
            for name,(ins,outs) in pending.items():
                self.stats['closure_checks']+=1
                if ins<=reachable:ready.append(name)
            if not ready:break
            for name in ready:
                _,outs=pending.pop(name);active.add(name);reachable|=outs;dynamic|=outs
        self.dynamic=frozenset(dynamic);self.active=frozenset(active)
        self.stats['unreachable_definitions']=len(pending)
        for ids in agenda.idx.values():
            for i in ids:self.add_fact(i,agenda.facts[i])
        # A rigid incompatibility with all terminal leaf facts is a permanent
        # reason to suppress a definition across *every* goal in this context.
        blocked=set()
        for rows in agenda.by_output.values():
            for q,c,_,_ in rows:
                if q.name not in active or q.name in blocked:continue
                if any(not self.facts[p.op].match(rename(p,0)) for p in c.inputs if p.op not in self.dynamic):blocked.add(q.name)
        self.stats['static_pruned_definitions']=len(blocked)
        for tag,rows in agenda.by_output.items():
            ix=Index(self.stats)
            for i,(q,c,j,p) in enumerate(rows):
                if q.name not in active:self.stats['unreachable_outputs']+=1
                elif q.name in blocked:self.stats['static_pruned_outputs']+=1
                else:ix.add(i,rename(p,0))
            self.outputs[tag]=ix
    def add_fact(self,i,t):self.facts[t.op].add(i,t)
    def fact_ids(self,t):
        ix=self.facts[t.op];mask=ix.match(t)
        self.stats['fact_skips']+=ix.all.bit_count()-mask.bit_count()
        return tuple(ix.ids(mask))
    def output_rows(self,t):
        rows=self.a.by_output[t.op];ix=self.outputs.get(t.op)
        if ix is None:return ()
        mask=ix.match(t);self.stats['output_skips']+=len(rows)-mask.bit_count()
        return tuple(rows[i] for i in ix.ids(mask))
    def supported(self,children,bindings):
        """Joint support of mandatory terminal goals. A False answer is exact
        *for the fixed leaf catalogue*. Future trace/direct tags were excluded.
        Unknown due to any guard budget is deliberately treated as possible.
        """
        try:terms=tuple(self.resolve(g.term,bindings) for g in children if g.term.op not in self.dynamic)
        except S.SearchIncomplete:
            self.stats['guard_fallbacks']+=1;return True
        if not terms:return True
        self.stats['guard_checks']+=1
        # Branch-local namespaces made canonical for reuse without conflating
        # co-reference. The cache stores only yes/no, not variable bindings.
        names={}
        def norm(t):
            if t.op==META:
                if t.args not in names:names[t.args]=len(names)
                return T.Node(META,t.args[0],0,names[t.args])
            return T.Node(t.op,*(norm(x) if isinstance(x,T.Node) else x for x in t.args))
        normalized=tuple(norm(t) for t in terms)
        key=D.canonical(R.encode(normalized))
        if key in self.guard_cache:
            self.stats['guard_cache_hits']+=1
            ok=self.guard_cache[key]
            if not ok:self.stats['guard_pruned']+=1
            return ok
        local=0
        def join(todo,s):
            nonlocal local
            if not todo:return True
            pools=[]
            for i,t in enumerate(todo):
                t=self.resolve(t,s);ix=self.facts[t.op]
                start=self.stats['index_lookups'];mask=ix.match(t)
                self.stats['guard_index_lookups']+=self.stats['index_lookups']-start
                if not mask:return False
                pools.append((mask.bit_count(),i,t,mask,ix))
            _,i,t,mask,ix=min(pools,key=lambda x:(x[0],x[1]))
            for j in ix.ids(mask):
                if local>=32 or self.stats['guard_trials']>=self.guard_budget:raise S.SearchIncomplete('dispatch guard budget')
                local+=1;self.stats['guard_trials']+=1
                result=self.unify(t,self.a.facts[j],s)
                if result is not None and join(todo[:i]+todo[i+1:],result):return True
            return False
        try:ok=join(normalized,{})
        except S.SearchIncomplete:
            self.stats['guard_fallbacks']+=1;return True
        if len(self.guard_cache)<self.a.limits.states:self.guard_cache[key]=ok
        if not ok:self.stats['guard_pruned']+=1
        return ok
