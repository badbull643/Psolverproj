"""V201 checked, demand-indexed scalar proof programs.

A demand is a residual exact aggregate (active coordinates, available global
resource, unary contextual restrictions). Construct a finite acyclic program
from typed obligations; the interpreter independently reconstructs every
case, product, and one-sided bound. No expected answer or table in the wire.
"""
import collections, json, math
from . import interface_program as I, program_kernel as K, residual_unified as U
Invalid=K.Invalid
members=I.members

class Residual:
    def __init__(self,model,m):
        self.g=model;self.m=m;self.alg=model.alg;self.kind=model.kind
        self.initial=(model.full,(1<<model.q)-1 if model.q else 0,())
        self.components_cache={}
        self.stats=collections.Counter()
    def mask(self,state,v,mods=None):
        s,avail,rs=state
        if not s>>v&1:raise Invalid('inactive demand coordinate')
        return (dict(rs) if mods is None else mods).get(v,self.g.masks[v] & avail if self.g.q else self.g.masks[v])
    def canonical(self,s,avail,rs):
        if not s:return (0,0,())
        if self.g.q and avail.bit_count()<s.bit_count():return (s,avail,tuple(sorted(rs.items())))
        out=[]
        for v,z in sorted(rs.items()):
            if s>>v&1:
                base=self.g.masks[v] & avail if self.g.q else self.g.masks[v]
                z &= base
                if z!=base:out.append((v,z))
        return s,avail,tuple(out)
    def validate(self,state):
        s,avail,rs=state
        if type(s)is not int or not 0<=s<=self.g.full or type(avail)is not int or not 0<=avail<(1<<self.g.q if self.g.q else 1):raise Invalid('bad demand scope')
        if type(rs)is not tuple or any(type(v)is not int or not 0<=v<self.g.n or not s>>v&1 or type(z)is not int or not 0<=z<1<<self.g.sizes[v] for v,z in rs):raise Invalid('bad residual context')
        # Empty residual has no resource demand; all other contexts are exact.
        if self.canonical(s,avail,dict(rs))!=state:raise Invalid('noncanonical residual context')
    def plus(self,a,b):
        if a is None:return b
        if b is None:return a
        return self.alg.plus(a,b)
    def times(self,a,b):
        if a is None or b is None:return None
        return self.alg.times(a,b)
    def weight(self,v,x):
        return self.alg.weight(self.g.scores[v][x]) if self.kind in ('minimum','maximum','total') else self.alg.one
    def condition(self,state,v,x):
        s,avail,rs=state;mods=dict(rs)
        if not self.mask(state,v,mods)>>x&1:raise Invalid('case not in carrier')
        rem=s^(1<<v);mods.pop(v,None)
        if self.g.q:avail &= ~(1<<x)
        for u in members(self.g.adjmask[v]&rem):
            self.m.pay('demand_constraint')
            base=self.g.masks[u] & avail if self.g.q else self.g.masks[u]
            mods[u]=mods.get(u,base)&self.g.adj[v][u][x]
        self.m.pay('demand_context',1+len(mods)//8)
        return self.canonical(rem,avail,mods)
    def groups(self,state,v):
        # Two assignments with indistinguishable remaining demands need just
        # one child. Aggregate their distinct weights exactly, not by samples.
        groups={}
        for x in members(self.mask(state,v)):
            self.m.pay('demand_case')
            child=self.condition(state,v,x);w=self.weight(v,x)
            if child in groups:self.stats['equivalent_cases']+=1
            groups[child]=self.plus(groups.get(child),w)
        rows=list(groups.items())
        if self.kind in ('minimum','maximum'):rows.sort(key=lambda r:r[1],reverse=self.kind=='maximum')
        return rows
    def components(self,state):
        s,avail,rs=state
        if s not in self.components_cache:
            rem=s;parts=[]
            while rem:
                f=rem&-rem;part=f
                while f:
                    self.m.pay('demand_component',1+f.bit_count()//8)
                    z=0
                    for v in members(f):z|=self.g.adjmask[v]&rem
                    f=z&~part;part|=f
                parts.append(part);rem&=~part
            self.components_cache[s]=tuple(parts)
        parts=self.components_cache[s]
        if len(parts)<2:return ()
        if self.g.q:
            # Global injectivity is a dependency unless exact value supports
            # of components are disjoint. No optimistic separation.
            used=0;mods=dict(rs)
            for p in parts:
                support=0
                for v in members(p):
                    self.m.pay('demand_resource_support');support|=self.mask(state,v,mods)
                if support&used:return ()
                used|=support
        return tuple(self.canonical(p,avail,dict(rs)) for p in parts)
    def terminal(self,state):
        s,avail,rs=state
        if not s:return True,self.alg.one
        mods=dict(rs);vs=members(s)
        if self.g.q and avail.bit_count()<s.bit_count():return True,None
        masks=[]
        for v in vs:
            self.m.pay('demand_domain',1)
            a=self.mask(state,v,mods)
            if not a:return True,None
            masks.append(a)
        if any(self.g.adjmask[v]&s for v in vs):return False,None
        if not self.g.q:
            z=self.alg.one
            for v,a in zip(vs,masks):
                w=None
                for x in members(a):
                    self.m.pay('demand_free_value');w=self.plus(w,self.weight(v,x))
                z=self.times(z,w)
            return True,z
        # Closed independent injective carrier on an identical residual support.
        # Existing used-resource premise from V200; elementary product rule.
        if len(set(masks))!=1:return False,None
        n=len(vs);q=masks[0].bit_count()
        if q<n:return True,None
        mass=math.perm(q,n)
        self.m.pay('demand_injective_closed',1+n)
        if self.kind=='count':return True,mass
        if self.kind=='exists':return True,1
        if self.kind=='total':
            z=0
            for v in vs:
                for x in members(masks[0]):
                    self.m.pay('demand_injective_score');z+=self.g.scores[v][x]
            return True,(mass,math.perm(q-1,n-1)*z)
        z=0
        for v in vs:
            xs={self.g.scores[v][x] for x in members(masks[0])}
            self.m.pay('demand_injective_score',q)
            if len(xs)!=1:return False,None
            z+=next(iter(xs))
        return True,z
    def bound(self,state):
        """Necessary one-sided scalar demand for extrema, not an equality.
        Forget all cross-coordinate constraints: exact independent relaxation.
        """
        if self.kind not in ('minimum','maximum'):raise Invalid('nonextremum bound')
        s,avail,rs=state;mods=dict(rs);z=0
        if self.g.q and avail.bit_count()<s.bit_count():return None
        f=max if self.kind=='maximum' else min
        for v in members(s):
            a=self.mask(state,v,mods)
            if not a:return None
            self.m.pay('demand_bound_cell',1+a.bit_count()//8)
            z+=f(self.g.scores[v][x] for x in members(a))
        return z
    def redundant(self,state,weight,current):
        if current is None:return False
        if self.kind=='exists':return bool(current)
        if self.kind not in ('minimum','maximum'):return False
        x=self.bound(state)
        if x is None:return True
        return weight+x<=current if self.kind=='maximum' else weight+x>=current
    def variable(self,state):
        # Forced obligation first, otherwise lexical coordinate. No fitted
        # graph order, problem IDs, or search over layouts.
        s,_,rs=state;mods=dict(rs);vs=members(s)
        for v in vs:
            self.m.pay('demand_forced_probe')
            if self.mask(state,v,mods).bit_count()==1:return v
        return vs[0]
    def make(self,start,bounds=True):
        """Construct a proof program from unresolved exact requests. The
        construction output is a DAG of rule applications with no answer rows.
        """
        rows=[];memo={}
        def go(st):
            self.m.pay('demand_request',1+len(st[2])//8)
            if st in memo:
                self.stats['reused_demands']+=1;return memo[st]
            done,value=self.terminal(st)
            if done:row=['terminal'];self.stats['terminal']+=1
            else:
                parts=self.components(st)
                if parts:
                    refs=[];value=self.alg.one
                    for p in parts:
                        i,z=go(p);refs.append(i);value=self.times(value,z)
                    row=['product',refs];self.stats['product']+=1
                else:
                    v=self.variable(st);refs=[];value=None
                    for child,weight in self.groups(st,v):
                        if bounds and self.redundant(child,weight,value):
                            refs.append(-1);self.stats['weaker_demands']+=1;continue
                        i,z=go(child);refs.append(i);value=self.plus(value,self.times(weight,z))
                    row=['case',v,refs];self.stats['case']+=1
            self.m.pay('demand_instruction',1+(len(row[-1])//8 if isinstance(row[-1],list) else 0))
            i=len(rows);rows.append(row);memo[st]=(i,value);return i,value
        root,value=go(start);self.stats['program_nodes']=len(rows)
        assert root==len(rows)-1
        return rows,value
    def replay(self,start,rows):
        """Independent traversal validates the proposed rule and all necessary
        children, including the exact premise of every skipped scalar demand.
        Producer's variable selection is NOT replayed or trusted.
        """
        if type(rows)is not list or not rows:raise Invalid('empty demand program')
        seen={};states={}
        def go(st,i,parent):
            if type(i)is not int or not 0<=i<parent:raise Invalid('nonacyclic demand dependency')
            self.m.pay('demand_replay_request',1+len(st[2])//8)
            if i in seen:
                if seen[i][0]!=st:raise Invalid('reused proof under different residual demand')
                return seen[i][1]
            if st in states and states[st]!=i:raise Invalid('duplicate demand program')
            states[st]=i
            row=rows[i]
            if type(row)is not list or not row:raise Invalid('bad instruction')
            op=row[0]
            if op=='terminal' and len(row)==1:
                done,z=self.terminal(st)
                if not done:raise Invalid('unproved terminal')
            elif op=='product' and len(row)==2:
                parts=self.components(st);refs=row[1]
                if not parts or type(refs)is not list or len(parts)!=len(refs):raise Invalid('incomplete or dependent product')
                z=self.alg.one
                for part,j in zip(parts,refs):z=self.times(z,go(part,j,i))
            elif op=='case' and len(row)==3:
                v,refs=row[1:]
                if type(v)is not int or not 0<=v<self.g.n or not st[0]>>v&1:raise Invalid('invalid decision coordinate')
                groups=self.groups(st,v)
                if not groups or type(refs)is not list or len(groups)!=len(refs):raise Invalid('nonexhaustive case program')
                z=None
                for (child,w),j in zip(groups,refs):
                    if type(j)is int and j==-1:
                        if not self.redundant(child,w,z):raise Invalid('unproved parent demand')
                    else:z=self.plus(z,self.times(w,go(child,j,i)))
            else:raise Invalid('unrecognised proof instruction')
            seen[i]=(st,z);return z
        z=go(start,len(rows)-1,len(rows))
        if len(seen)!=len(rows):raise Invalid('unused demand proof instruction')
        return z
    def answer(self,z):
        if z is not None and self.kind in ('minimum','maximum','total'):z=self.alg.times(z,self.alg.weight(self.g.offset))
        return self.alg.answer(z)

def wire(rows):return json.dumps(rows,separators=(',',':'))
