"""V186 finite relation VM. A literal query becomes a network of exact
functional relations; any variable can be eliminated by a checked program.
No domain-specific technique, width, arity or state-count threshold.
The trusted semantics are finite-domain lowering, total scalar operations,
and distributivity of the four reducer algebras (see THEORY.md).
"""
import collections, itertools, math, operator, time, hashlib, json
from fractions import Fraction
from . import mission as M, reasoning as R, residual_unified as U, terms as T

class Invalid(ValueError): pass
def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def fn(op, vals):
    if op=='add': return sum(vals)
    if op=='mul': return math.prod(vals)
    if op=='and': return all(vals)
    if op=='or': return any(vals)
    if op=='if': return vals[1] if vals[0] else vals[2]
    if op=='tuple': return tuple(vals)
    if op=='min_valid': return min((v for v in vals if v is not None),default=None)
    if op=='max_valid': return max((v for v in vals if v is not None),default=None)
    return {**T.ARITH,'num':lambda x:0+x,'bool':bool,'neg':operator.neg,
            'abs':abs,'not':operator.not_}[op](*vals)

class Algebra:
    def __init__(self,kind):
        self.kind=kind
        self.one=(1,0) if kind=='total' else 0 if kind in ('minimum','maximum') else 1
    def weight(self,x):
        if type(x) not in (int,bool,Fraction) or self.kind in ('minimum','maximum') and type(x) is bool:raise Invalid('unsupported exact scalar score')
        return (1,x) if self.kind=='total' else 0+x
    def plus(self,a,b):
        if self.kind=='total':return a[0]+b[0],a[1]+b[1]
        if self.kind=='minimum':return min(a,b)
        if self.kind=='maximum':return max(a,b)
        return a+b
    def times(self,a,b):
        if self.kind=='total':return a[0]*b[0],a[0]*b[1]+b[0]*a[1]
        if self.kind in ('minimum','maximum'):return a+b
        return a*b
    def free(self,n):
        return (n,0) if self.kind=='total' else 0 if self.kind in ('minimum','maximum') else n
    def answer(self,x):
        if self.kind=='total':return x[1] if x is not None else 0
        if self.kind=='exists':return x is not None and x!=0
        if self.kind=='forall':return x is None or x==0
        if self.kind=='count':return x if x is not None else 0
        if x is None:raise Invalid('empty optimization')
        return x

class Graph:
    def __init__(self,m,kind,domains):
        self.m=m;self.alg=Algebra(kind);self.domains=list(domains)
        self.factors={};self.next_id=0;self.live=set(range(len(domains)));self.inc={i:set() for i in self.live}
        self.history=[];self.peak=0
    def newvar(self,vals):
        i=len(self.domains);self.domains.append(tuple(vals));self.live.add(i);self.inc[i]=set();return i
    def add(self,scope,rows):
        scope=tuple(scope)
        if tuple(sorted(set(scope)))!=scope or not set(scope)<=self.live:raise Invalid('factor scope')
        self.m.pay('factor_record',1+len(scope));i=self.next_id;self.next_id+=1
        self.factors[i]=(scope,rows);self.peak=max(self.peak,len(rows))
        for v in scope:self.inc[v].add(i)
        return i
    def remove(self,i):
        scope,rows=self.factors.pop(i)
        for v in scope:self.inc[v].remove(i)
        return scope,rows
    def size(self,scope):return math.prod(len(self.domains[i]) for i in scope)
    def signature(self,v):
        # Generic rooted incidence signature. Matching is a heuristic, not a proof.
        self.m.pay('signature',1+len(self.inc[v]))
        scopes=[self.factors[i][0] for i in sorted(self.inc[v])]
        others=set().union(*map(set,scopes))-{v}
        return [sorted(len(s) for s in scopes),sorted(sum(u in s for s in scopes) for u in others)]
    def estimate(self,v):
        ids=self.inc[v];self.m.pay('plan_score',1+len(ids))
        scope=set().union(*(self.factors[i][0] for i in ids))
        return (self.size(scope),len(scope),sum(len(self.factors[i][1]) for i in ids),v)
    def join(self,a,b):
        sa,ra=self.factors[a];sb,rb=self.factors[b]
        common=sorted(set(sa)&set(sb));scope=tuple(sorted(set(sa)|set(sb)))
        if len(ra)>len(rb):sa,sb,ra,rb=sb,sa,rb,ra
        ka=[sa.index(i) for i in common];kb=[sb.index(i) for i in common]
        lookup=collections.defaultdict(list)
        for row,val in ra.items():
            self.m.pay('join_index');lookup[tuple(row[i] for i in ka)].append((row,val))
        src=[(0,sa.index(i)) if i in sa else (1,sb.index(i)) for i in scope];rows={}
        for row,val in rb.items():
            self.m.pay('join_probe')
            for row2,val2 in lookup.get(tuple(row[i] for i in kb),()):
                self.m.pay('join_emit');key=tuple((row2,row)[j][k] for j,k in src)
                rows[key]=self.alg.times(val2,val)
        self.remove(a);self.remove(b);return self.add(scope,rows)
    def eliminate(self,v):
        if type(v) is not int or v not in self.live:raise Invalid('illegal elimination')
        self.m.pay('elimination')
        sig=self.signature(v);ids=set(self.inc[v]);before=self.m.paid
        scope=sorted(set().union(*(self.factors[i][0] for i in ids))-{v})
        joins=[]
        # Pair selection is a generic size preference. Exact results do not
        # depend on this order. All pairs eligible.
        while len(ids)>1:
            def cost(ab):
                a,b=ab;self.m.pay('join_plan');sa,ra=self.factors[a];sb,rb=self.factors[b]
                return min(len(ra)*len(rb),self.size(set(sa)|set(sb))),len(set(sa)|set(sb)),a,b
            a,b=min(itertools.combinations(sorted(ids),2),key=cost);ids.remove(a);ids.remove(b)
            c=self.join(a,b);ids.add(c);joins.append([a,b,c])
        if ids:
            j=ids.pop();s,rows=self.remove(j);p=s.index(v);out={}
            for k,w in rows.items():
                self.m.pay('reduce_row');key=k[:p]+k[p+1:]
                out[key]=self.alg.plus(out[key],w) if key in out else w
        else:out={():self.alg.free(len(self.domains[v]))} if self.domains[v] else {}
        self.live.remove(v);del self.inc[v];result=self.add(scope,out)
        self.history.append(dict(var=v,signature=sig,boundary=scope,joins=joins,output=result,rows=len(out),work=self.m.paid-before))
        return tuple(scope)
    def quotient(self,v):
        """Exact indistinguishability of all incident weighted factor slices.
        Replace a variable by its equivalence classes, preserving multiplicity
        in the count/total algebra. No finite sample is extrapolated."""
        if type(v) is not int or v not in self.live:raise Invalid('quotient variable')
        self.m.pay('quotient_request')
        ids=sorted(self.inc[v]);n=len(self.domains[v])
        self.m.pay('quotient_domain',n);slices=[[] for _ in range(n)]
        for f in ids:
            scope,rows=self.factors[f];p=scope.index(v)
            for row,w in rows.items():
                self.m.pay('quotient_row')
                slices[row[p]].append((f,row[:p]+row[p+1:],w))
        groups={};mapping=[];sizes=[]
        for z in slices:
            self.m.pay('quotient_signature',1+len(z))
            key=tuple(sorted(z,key=lambda q:(q[0],q[1])))
            if key not in groups:groups[key]=len(sizes);sizes.append(0)
            k=groups[key];mapping.append(k);sizes[k]+=1
        if len(sizes)==n:return None
        # No computation has mutated the network yet. Check every projection
        # and coalesce equal rows; the exact class invariant justifies it.
        replacements=[]
        for f in ids:
            scope,rows=self.factors[f];p=scope.index(v);rr={}
            for row,w in rows.items():
                self.m.pay('quotient_rewrite');q=row[:p]+(mapping[row[p]],)+row[p+1:]
                if q in rr and rr[q]!=w:raise Invalid('quotient weight mismatch')
                rr[q]=w
            replacements.append((f,scope,rr))
        for f,scope,rr in replacements:self.remove(f);self.add(scope,rr)
        self.domains[v]=tuple(range(len(sizes)))
        self.add((v,),{(j,):self.alg.free(k) for j,k in enumerate(sizes)})
        return dict(var=v,mapping=mapping,sizes=sizes)
    def finish(self):
        if self.live:raise Invalid('incomplete program')
        value=self.alg.one
        for s,r in self.factors.values():
            self.m.pay('finish')
            if s:raise Invalid('non-scalar result')
            if not r:value=None;break
            value=self.alg.times(value,r[()])
        return self.alg.answer(value)

class Compiler:
    def __init__(self,e,g):
        self.e=e;self.g=g;self.m=g.m;self.cache={};self.events=[];self.models={}
    def eval(self,i,env,memo):
        self.m.pay('scalar_evaluation')
        if i in memo:return memo[i]
        o,a=self.e.nodes[i]
        if o=='lit':v=self.e.value(i)
        elif o=='slot':v=env[a]
        else:v=fn(o,[self.eval(j,env,memo) for j in a])
        memo[i]=v;return v
    def rows(self,scope):
        for row in itertools.product(*(range(len(self.g.domains[v])) for v in scope)):
            self.m.pay('relation_row');yield row
    def distinct(self,v,vals,seen):
        key=json.dumps(R.encode(v),sort_keys=True,separators=(',',':'))
        if key not in seen:seen[key]=len(vals);vals.append(v)
        return seen[key]
    def relation(self,scope,worker,label,role='value'):
        rows={};vals=[];seen={}
        for r in self.rows(scope):
            v=worker(r)
            if role=='predicate':
                if bool(v):rows[r]=self.g.alg.one
            elif role=='score':rows[r]=self.g.alg.weight(v)
            else:rows[r+(self.distinct(v,vals,seen),)]=self.g.alg.one
        self.events.append(dict(role=role,operation=label,scope=list(scope),rows=len(rows)))
        if role!='value':self.g.add(scope,rows);return None
        out=self.g.newvar(vals);self.g.add((*scope,out),rows);return out
    def table(self,i,role):
        scope=tuple(sorted(self.e.deps[i]))
        return self.relation(scope,lambda row:self.eval(i,{v:self.g.domains[v][j] for v,j in zip(scope,row)},{}),
                             ['table',i],role)
    def gate(self,o,args,label):
        scope=tuple(sorted(set(args)))
        pos=[scope.index(a) for a in args]
        return self.relation(scope,lambda row:fn(o,[self.g.domains[a][row[p]] for a,p in zip(args,pos)]),label)
    def model(self,i):
        """Economic estimate, not a semantic proof. Finite image cardinality
        bounds and interval estimates are used only to choose representation."""
        if i in self.models:return self.models[i]
        self.m.pay('representation_candidate')
        o,a=self.e.nodes[i];direct=self.g.size(self.e.deps[i])
        if o=='slot' or o=='lit':
            vs=self.e.slots[a] if o=='slot' else (self.e.value(i),)
            interval=(min(vs),max(vs)) if vs and all(type(v) in (int,bool) for v in vs) else None
            result=(0,len(vs),interval,True,1)
        else:
            ms=[self.model(j) for j in a];complexity=1+sum(x[4] for x in ms)
            cost=sum(x[0] for x in ms);interval=None
            def image(op,ps):
                sizes=[x[0] for x in ps];ivs=[x[1] for x in ps];n=math.prod(sizes);iv=None
                if op in ('eq','ne','lt','le','and','or','not','bool'):iv=(0,1)
                elif all(x is not None for x in ivs):
                    if op=='add':iv=(sum(x[0] for x in ivs),sum(x[1] for x in ivs))
                    elif op=='mul' and len(ivs)==2:
                        x,y=ivs;v=[a*b for a in x for b in y];iv=(min(v),max(v))
                    elif op=='sub':iv=(ivs[0][0]-ivs[1][1],ivs[0][1]-ivs[1][0])
                    elif op=='num':iv=ivs[0]
                    elif op=='neg':iv=(-ivs[0][1],-ivs[0][0])
                    elif op=='abs':iv=(0,max(map(abs,ivs[0])))
                    elif op=='if':iv=(min(ivs[1][0],ivs[2][0]),max(ivs[1][1],ivs[2][1]))
                return min(n,iv[1]-iv[0]+1) if iv is not None else n,iv
            ps=[(x[1],x[2]) for x in ms]
            if o in ('add','mul','and','or') and len(ps)>2:
                while len(ps)>1:
                    x,y=min(itertools.combinations(range(len(ps)),2),key=lambda xy:(ps[xy[0]][0]*ps[xy[1]][0],*xy))
                    self.m.pay('representation_grouping',len(ps)*(len(ps)-1)//2)
                    cost+=8*ps[x][0]*ps[y][0];v=image(o,[ps[x],ps[y]])
                    ps=[p for j,p in enumerate(ps) if j not in (x,y)]+[v]
                card,interval=ps[0]
            else:
                cost+=8*math.prod(x[0] for x in ps);card,interval=image(o,ps)
            dc=direct*(complexity+1);use_table=dc<=cost
            result=(min(dc,cost),min(card,direct),interval,use_table,complexity)
        self.models[i]=result;return result
    def value(self,i):
        if i in self.cache:return self.cache[i]
        o,a=self.e.nodes[i]
        if o=='slot':return a
        if o=='lit':
            v=self.g.newvar((self.e.value(i),));self.cache[i]=v;return v
        if self.model(i)[3]:
            v=self.table(i,'value')
        else:
            refs=[self.value(j) for j in a]
            if o in ('add','mul','and','or') and len(refs)>2:
                while len(refs)>1:
                    def cost(ab):
                        x,y=ab;self.m.pay('grouping_candidate')
                        return len(self.g.domains[refs[x]])*len(self.g.domains[refs[y]]),x,y
                    x,y=min(itertools.combinations(range(len(refs)),2),key=cost)
                    v=self.gate(o,(refs[x],refs[y]),['group',i,o]);refs=[a for j,a in enumerate(refs) if j not in (x,y)]+[v]
                v=refs[0]
            else:v=self.gate(o,refs,['gate',i,o])
        self.cache[i]=v;return v
    def root(self,i,role):
        o,a=self.e.nodes[i]
        # Distributivity: predicate conjunction = product of indicators;
        # additive score = product in the additive-score algebra.
        split=(role=='predicate' and o=='and') or (role=='score' and o=='add')
        if split:
            self.events.append(dict(role=role,operation=['split',i,o],scope=sorted(self.e.deps[i])))
            for j in a:self.root(j,role)
            return
        if o in ('lit','slot') or self.model(i)[3]:
            self.table(i,role)
        else:
            v=self.value(i);self.relation((v,),lambda row:self.g.domains[v][row[0]],['read',i],role)

def compile_graph(d,m):
    """Trusted literal compiler, using V185's scoped finite lowering."""
    e=U.Expr(m);t=R.decode(d['term']);p=d['parameters'];o=t.op
    if o not in ('count','exists','forall','total','maximum','minimum'):
        raise U.Unsupported('not a finite scalar binder')
    q,dom,*body=t.args;ob,valid=e.object(e.build(dom,{},p));env={q.args[0]:ob}
    c=e.scalar(e.build(body[-1],env,p))
    if o=='forall':c=e.op('not',c)
    c=e.op('and',valid,c)
    s=e.scalar(e.build(body[0],env,p)) if o in ('total','maximum','minimum') else None
    g=Graph(m,o,e.slots);compiler=Compiler(e,g);compiler.root(c,'predicate')
    if s is not None:compiler.root(s,'score')
    return g,dict(original_slots=len(e.slots),derived_slots=len(g.domains)-len(e.slots),
                  factors=len(g.factors),candidate_assignments=math.prod(map(len,e.slots)),
                  representation=compiler.events,nodes=len(e.nodes))
