"""V120: checked mathematical schemes, distinct from learned program macros.

Exact ordered-ring fragment, with bounded polynomial normalization. All proof
multipliers must be certified nonnegative using literals or explicit premises.
Discovery (anti-unification, coefficient search and guard repair) is untrusted.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations
from collections import Counter
import json, math
from . import terms as T, reasoning as R, spaces as S

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'))

# Sparse polynomials: sorted tuple of atom identifiers -> rational coefficient.
ONE={():F(1)}
def add(a,b,k=F(1)):
    out=dict(a)
    for m,v in b.items():
        out[m]=out.get(m,F(0))+k*v
        if not out[m]: del out[m]
    if len(out)>128: raise ValueError('polynomial monomial limit')
    return out

def mul(a,b):
    out={}
    for m,v in a.items():
        for n,w in b.items():
            if len(m)+len(n)>8: raise ValueError('polynomial degree limit')
            p=tuple(sorted(m+n)); out[p]=out.get(p,F(0))+v*w
    out={m:v for m,v in out.items() if v}
    if len(out)>128: raise ValueError('polynomial monomial limit')
    return out

def scale(a,k): return {m:v*k for m,v in a.items() if v*k}

def poly(t,holes=False):
    if not isinstance(t,T.Node): raise ValueError('numeric term required')
    if sum(1 for _ in T.walk(t))>256: raise ValueError('term node limit')
    def go(u):
        if not isinstance(u,T.Node): raise ValueError('numeric term required')
        o,a=u.op,u.args
        if o=='const' and len(a)==1 and type(a[0]) in (int,F):
            return {():F(a[0])} if a[0] else {}
        if ((o in ('var','param') and len(a)==1 and type(a[0]) is str and a[0]) or
            (holes and o=='hole' and len(a)==1 and type(a[0]) is int and 0<=a[0]<8)):
            return {(canonical(R.encode(u)),):F(1)}
        if o=='neg' and len(a)==1: return scale(go(a[0]),-1)
        if o in ('add','sub','mul') and len(a)==2:
            p,q=map(go,a)
            return mul(p,q) if o=='mul' else add(p,q,-1 if o=='sub' else 1)
        raise ValueError('outside exact ordered-ring fragment')
    return go(t)

def residual(t,holes=False):
    if not isinstance(t,T.Node) or t.op not in ('le','lt') or len(t.args)!=2:
        raise ValueError('comparison required')
    return add(poly(t.args[1],holes),poly(t.args[0],holes),-1)

def from_poly(p):
    total=None
    for m,c in sorted(p.items()):
        term=T.wrap(c.numerator if c.denominator==1 else c)
        for i,atom in enumerate(m):
            t=R.decode(json.loads(atom))
            term=t if i==0 and c==1 else term*t
        total=term if total is None else total+term
    return T.wrap(0) if total is None else total

def sign(p,premises):
    """1: strictly positive; 0: nonnegative; -1: sign not certified."""
    if not p or set(p)=={()}:
        c=p.get((),F(0))
        return 1 if c>0 else 0 if c==0 else -1
    # Positive rational multiples of an explicit residual are also nonnegative.
    # This is an identity check, not sign search.
    best=-1
    for q,strict in premises:
        if not q or set(p)!=set(q): continue
        m=next(iter(q)); c=p[m]/q[m]
        if c>0 and p==scale(q,c): best=max(best,1 if strict else 0)
    return best

@dataclass(frozen=True,eq=False)
class Certificate:
    multipliers:tuple
    slack:F
    def to_data(self):
        return dict(multipliers=R.encode(self.multipliers),slack=R.encode(self.slack))
    @classmethod
    def from_data(cls,d):
        obj=cls(R.decode(d['multipliers']),R.decode(d['slack']))
        if obj.to_data()!=d: raise ValueError('noncanonical certificate')
        return obj
    def verify(self,premises,conclusion,holes=False):
        try:
            if type(self.multipliers) is not tuple or len(self.multipliers)!=len(premises) or not 1<=len(premises)<=4:
                return False
            if type(self.slack) not in (int,F) or self.slack<0: return False
            ps=tuple((residual(t,holes),t.op=='lt') for t in premises)
            total=scale(ONE,self.slack); strict=self.slack>0
            for t,(p,s) in zip(self.multipliers,ps):
                q=poly(t,holes); positive=sign(q,ps)
                if positive<0: return False
                total=add(total,mul(p,q)); strict|=s and positive==1
            return total==residual(conclusion,holes) and (conclusion.op=='le' or strict)
        except (ValueError,TypeError,IndexError,KeyError,AttributeError,ArithmeticError):
            return False

def linear_solution(columns,target):
    """Exact elimination; only independent column sets, no approximate fitting."""
    rows=sorted(set(target).union(*(set(c) for c in columns)))
    n=len(columns)
    mat=[[c.get(r,F(0)) for c in columns]+[target.get(r,F(0))] for r in rows]
    j=0
    for i in range(n):
        pivot=next((k for k in range(j,len(mat)) if mat[k][i]),None)
        if pivot is None: return None
        mat[j],mat[pivot]=mat[pivot],mat[j]
        q=mat[j][i]; mat[j]=[v/q for v in mat[j]]
        for k,row in enumerate(mat):
            if k!=j:
                q=row[i]; mat[k]=[a-q*b for a,b in zip(row,mat[j])]
        j+=1
    if any(row[-1] for row in mat[j:]): return None
    return tuple(mat[i][-1] for i in range(n))

def quotient(a,b):
    """Bounded exact single-divisor polynomial division (graded lex order)."""
    if not b: return None
    atoms=sorted({v for m in list(a)+list(b) for v in m})
    def order(m): return (len(m),tuple(m.count(x) for x in atoms))
    lead=max(b,key=order); out={}; rest=dict(a)
    for _ in range(128):
        if not rest: return out
        head=max(rest,key=order); counts=Counter(head)
        counts.subtract(lead)
        if any(c<0 for c in counts.values()): return None
        term={tuple(sorted(counts.elements())):rest[head]/b[lead]}
        out=add(out,term); rest=add(rest,mul(term,b),-1)
    return None

def discover(premises,conclusion,holes=False):
    """Try constant cone combinations, then one exact polynomial multiplier."""
    if not 1<=len(premises)<=4: return None
    ps=tuple(residual(t,holes) for t in premises); target=residual(conclusion,holes)
    cols=ps+(ONE,)
    for n in range(len(cols)+1):
        for ix in combinations(range(len(cols)),n):
            weights=linear_solution([cols[i] for i in ix],target)
            if weights is None or any(w<0 for w in weights): continue
            w=[F(0)]*len(cols)
            for i,v in zip(ix,weights): w[i]=v
            c=Certificate(tuple(T.wrap(v) for v in w[:-1]),w[-1])
            if c.verify(premises,conclusion,holes): return c
    for i,p in enumerate(ps):
        q=quotient(target,p)
        if q is None: continue
        w=[T.wrap(0)]*len(ps); w[i]=from_poly(q)
        c=Certificate(tuple(w),F(0))
        if c.verify(premises,conclusion,holes): return c
    # Lift a constant cone identity by a common known-sign polynomial.
    # This allows a second learning round to compress a composition of lemmas.
    for factor in ps:
        if not factor or set(factor)=={()}: continue
        q=quotient(target,factor)
        if q is None: continue
        for n in range(1,len(ps)+1):
            for ix in combinations(range(len(ps)),n):
                weights=linear_solution([ps[i] for i in ix],q)
                if weights is None or any(w<0 for w in weights): continue
                w=[T.wrap(0)]*len(ps)
                for i,v in zip(ix,weights): w[i]=from_poly(scale(factor,v))
                c=Certificate(tuple(w),F(0))
                if c.verify(premises,conclusion,holes): return c
    return None

def symbols(terms):
    return tuple(sorted({(u.op,u.args[0]) for t in terms for u in T.walk(t) if u.op in ('var','param')}))

def checked_sorts(premises,conclusion,cert,numeric_symbols):
    return set(symbols((*premises,conclusion,*cert.multipliers)))<=set(numeric_symbols)

def prove(premises,conclusion):
    """Produce a concrete replayable observation from the declared calculus."""
    from . import obligations as O
    c=discover(premises,conclusion)
    if c is None: return None
    n=len(premises)
    return O.Program(O.FactContext(premises,symbols((*premises,conclusion))),
                     (O.Step('algebra',0,(conclusion,canonical(c.to_data())),tuple(range(n))),),n)

def checked_step(facts,step,numeric_symbols=()):
    if (not step.premises or step.source!=step.premises[0] or
        any(type(i) is not int or not 0<=i<len(facts) for i in step.premises) or
        len(step.arguments)!=2 or type(step.arguments[1]) is not str):
        raise ValueError('invalid arithmetic proof link')
    conclusion,data=step.arguments
    c=Certificate.from_data(json.loads(data))
    premises=tuple(facts[i] for i in step.premises)
    if not c.verify(premises,conclusion): raise ValueError('invalid arithmetic certificate')
    if not checked_sorts(premises,conclusion,c,numeric_symbols): raise ValueError('missing exact-rational sort assumption')
    return conclusion

def hole_ids(t):
    return {u.args[0] for u in T.walk(t) if u.op=='hole'}

def replace(t,bindings):
    if t.op=='hole': return bindings[t.args[0]]
    return T.Node(t.op,*(replace(a,bindings) if isinstance(a,T.Node) else a for a in t.args))

def antiunify(sequents,validate=residual,statement_ops=('le','lt')):
    """Joint typed generalization shared by comparison and equality schemes."""
    if len(sequents)<2 or len({len(x) for x in sequents})!=1: raise ValueError('aligned examples required')
    for row in sequents:
        for t in row: validate(t)
    memo={}
    def go(ts):
        t=ts[0]
        if all(u.op==t.op and len(u.args)==len(t.args) for u in ts):
            if t.op in (*statement_ops,'add','sub','mul','neg'):
                return T.Node(t.op,*(go(tuple(u.args[i] for u in ts)) for i in range(len(t.args))))
            if t.op=='const' and all(R.same(t,u) for u in ts): return t
        if any(u.op in statement_ops for u in ts): raise ValueError('incompatible statement tags')
        key=tuple(canonical(R.encode(u)) for u in ts)
        if key not in memo: memo[key]=len(memo)
        if memo[key]>=8: raise ValueError('metavariable limit')
        return T.Node('hole',memo[key])
    return tuple(go(ts) for ts in zip(*sequents))

def match(pattern,actual,bindings):
    if not isinstance(actual,T.Node): return False
    if pattern.op=='hole':
        i=pattern.args[0]
        if i in bindings: return R.same(bindings[i],actual)
        try: poly(actual)
        except ValueError: return False
        bindings[i]=actual
        return True
    if pattern.op!=actual.op or len(pattern.args)!=len(actual.args): return False
    return all(match(p,a,bindings) if isinstance(p,T.Node) else R.same(p,a)
               for p,a in zip(pattern.args,actual.args))

@dataclass(frozen=True,eq=False)
class Lemma:
    premises:tuple
    conclusion:T.Node
    certificate:Certificate
    def __post_init__(self):
        if type(self.premises) is not tuple or not 1<=len(self.premises)<=4: raise ValueError('lemma arity')
        if not self.certificate.verify(self.premises,self.conclusion,holes=True): raise ValueError('unproved lemma')
        # Only quantified holes and numeric literals in a scheme, no hidden fixed symbols.
        for t in (*self.premises,self.conclusion,*self.certificate.multipliers):
            if any(u.op in ('var','param') for u in T.walk(t)): raise ValueError('free symbol in scheme')
        bound=set().union(*(hole_ids(t) for t in self.premises))
        used=hole_ids(self.conclusion).union(*(hole_ids(t) for t in self.certificate.multipliers))
        if not bound or not used<=bound: raise ValueError('unbound metavariable')
        # A scheme's comparison tree and numeric terms have already been type checked.
    @property
    def arity(self): return len(self.premises)
    def core(self):
        return dict(sort='exact_rational',premises=R.encode(self.premises),conclusion=R.encode(self.conclusion),certificate=self.certificate.to_data())
    @property
    def name(self): return 'lemma_'+sha256(canonical(self.core()).encode()).hexdigest()[:16]
    def applicability(self):
        d=T.param('descriptors'); keys=T.param('fact_keys'); sorts=T.param('numeric_symbols'); slot=T.var('_slot'); p=T.var('operands')
        domains=tuple(T.setof(slot,T.integers(0,T.card(d)-1),d[slot][0]==t.op) for t in self.premises)
        return T.setof(p,T.tuples(*domains),T.Node('lemma_legal',T.wrap(canonical(self.core())),keys,p,sorts))
    def to_data(self):
        return dict(name=self.name,core=self.core(),applicability=R.encode(self.applicability()))
    @classmethod
    def from_core(cls,d):
        if d.get('sort')!='exact_rational': raise ValueError('unknown lemma sort')
        result=cls(R.decode(d['premises']),R.decode(d['conclusion']),Certificate.from_data(d['certificate']))
        if result.core()!=d: raise ValueError('noncanonical lemma core')
        return result
    @classmethod
    def from_data(cls,d):
        l=cls.from_core(d['core'])
        if l.to_data()!=d: raise ValueError('inconsistent lemma declaration')
        return l
    def instantiate(self,premises):
        if len(premises)!=self.arity: raise ValueError('wrong number of lemma premises')
        bindings={}
        if not all(match(t,a,bindings) for t,a in zip(self.premises,premises)): raise ValueError('lemma premise mismatch')
        conclusion=replace(self.conclusion,bindings)
        cert=Certificate(tuple(replace(t,bindings) for t in self.certificate.multipliers),self.certificate.slack)
        if not cert.verify(premises,conclusion): raise ValueError('lemma instance outside certified fragment')
        return conclusion,cert

@lru_cache(maxsize=256)
def from_json(data): return Lemma.from_core(json.loads(data))
@lru_cache(maxsize=512)
def compiled(data): return T.fast(from_json(data).applicability())
def lemma_legal(data,keys,indices,numeric_symbols):
    try:
        l=from_json(data)
        if len(indices)!=l.arity or any(type(i) is not int or not 0<=i<len(keys) for i in indices): return False
        premises=tuple(R.decode(json.loads(keys[i])) for i in indices)
        conclusion,cert=l.instantiate(premises)
        return checked_sorts(premises,conclusion,cert,numeric_symbols)
    except (ValueError,TypeError,IndexError,KeyError,AttributeError,ArithmeticError):
        return False

def choices(l,descriptors,keys,numeric_symbols):
    counts=Counter(d[0] for d in descriptors)
    if math.prod(counts[t.op] for t in l.premises)>16384: raise S.SearchIncomplete('lemma operand tuple budget')
    return sorted(compiled(canonical(l.core()))({'descriptors':descriptors,'fact_keys':keys,'numeric_symbols':numeric_symbols}))

def counterexample(premises,conclusion,horizon=2):
    """Use the existing ordinary bounded existential witness engine, not a proof by sampling."""
    from .evaluate import witness_term
    ids=sorted(set().union(*(hole_ids(t) for t in (*premises,conclusion))))
    if not ids or (2*horizon+1)**len(ids)>20000: return dict(status='probe_budget')
    x=T.var('_assignment'); binding={k:x[i] for i,k in enumerate(ids)}
    query=T.exists(x,T.tuples(*(T.integers(-horizon,horizon) for _ in ids)),
                   T.And(*(tuple(replace(t,binding) for t in premises)+(T.Not(replace(conclusion,binding)),))))
    result=witness_term(query,{})
    return dict(status='counterexample' if result['value'] else 'no_counterexample_in_grid',
                horizon=horizon,query=R.encode(query),assignment=dict(zip(map(str,ids),result['witness'])) if result['value'] else None)

def repair(premises,conclusion):
    """Infer a sign guard from a polynomial divisibility identity, not sample fitting."""
    if len(premises)!=1: return None
    p=residual(premises[0],True); target=residual(conclusion,True)
    q=quotient(target,p)
    if q is None or not q or set(q)=={()}: return None
    if conclusion.op=='lt' and premises[0].op!='lt': return None
    factor=from_poly(q)
    guard=T.wrap(0)<factor if conclusion.op=='lt' else T.wrap(0)<=factor
    ps=premises+(guard,); c=Certificate((factor,T.wrap(0)),F(0))
    return Lemma(ps,conclusion,c) if c.verify(ps,conclusion,True) else None

class Learner:
    """Explicit examples -> candidate statement schemes -> independently verified promotion."""
    def __init__(self): self.examples={}
    def observe(self,program):
        from . import obligations as O
        if not isinstance(program.obligation,O.FactContext): return False
        result=program.run()
        row=program.obligation.assumptions+(result,)
        if not 2<=len(row)<=5 or any(R.same(result,t) for t in row[:-1]): return False
        try:
            for t in row: residual(t)
            if not set(symbols(row))<=set(program.obligation.numeric_symbols): return False
        except ValueError: return False
        # A permutation of the very same premises is not a new observation.
        canonical_row=tuple(sorted(row[:-1],key=lambda t:canonical(R.encode(t))))+(row[-1],)
        key=sha256(canonical(R.encode(canonical_row)).encode()).hexdigest()
        if key in self.examples: return False
        self.examples[key]=(row,program)
        return True
    def learn(self,max_pairs=128):
        found={}; audit=[]; attempted=0; truncated=False
        for (ka,(a,_)),(kb,(b,_)) in combinations(self.examples.items(),2):
            tags=tuple(t.op for t in a[:-1])
            if sorted(tags)!=sorted(t.op for t in b[:-1]) or a[-1].op!=b[-1].op: continue
            if attempted>=max_pairs: truncated=True; break
            attempted+=1
            attempts=[]; seen=set()
            # At most 4! alignments; original order first. A valid scheme need
            # not depend on the presentation order of evidence premises.
            for order in permutations(range(len(b)-1)):
                aligned=tuple(b[i] for i in order)+(b[-1],)
                if tuple(t.op for t in aligned[:-1])!=tags: continue
                key=canonical(R.encode(aligned))
                if key in seen: continue
                seen.add(key)
                report=dict(examples=[ka,kb],alignment=list(order))
                try:
                    row=antiunify((a,aligned)); ps,conclusion=row[:-1],row[-1]
                    c=discover(ps,conclusion,True)
                    report['candidate']=R.encode(row)
                    if c is not None: lemma=Lemma(ps,conclusion,c); report['status']='certified'
                    else:
                        report['unrestricted_probe']=counterexample(ps,conclusion)
                        lemma=repair(ps,conclusion)
                        report['status']='guard_repaired' if lemma else 'unproved'
                        if lemma: report['inferred_guard']=R.encode(lemma.premises[-1])
                    if lemma:
                        # Both original checked examples must support this scheme,
                        # with inferred guards also proved under their assumptions.
                        if not all(supports(lemma,x) for x in (a,aligned)):
                            report['status']='guard_not_supported_by_examples'
                        else:
                            found[lemma.name]=lemma; report['lemma']=lemma.name
                            attempts.append(report); break
                except (ValueError,TypeError,ArithmeticError) as e:
                    report.update(status='unsupported',reason=str(e))
                attempts.append(report)
            if attempts:
                selected=len(attempts)-1 if 'lemma' in attempts[-1] else 0
                report=dict(attempts[selected])
                report['alignments_tried']=len(attempts)
                report['other_alignments']=[r for i,r in enumerate(attempts) if i!=selected]
                audit.append(report)
        return tuple(found.values())[:16],dict(observations=len(self.examples),pairs=attempted,truncated=truncated or len(found)>16,candidates=audit)

def supports(lemma,row):
    bindings={}; ps=row[:-1]
    if not all(match(p,a,bindings) for p,a in zip(lemma.premises,ps)): return False
    if not match(lemma.conclusion,row[-1],bindings): return False
    # Repairs may add a guard that follows exactly from source premises or is constant true.
    try: extras=tuple(replace(p,bindings) for p in lemma.premises[len(ps):])
    except KeyError: return False
    if any(discover(ps,g) is None for g in extras): return False
    result,_=lemma.instantiate(ps+extras)
    return R.same(result,row[-1])

@dataclass(frozen=True)
class Library:
    lemmas:tuple
    def __post_init__(self):
        if type(self.lemmas) is not tuple or len(self.lemmas)>16 or any(not isinstance(l,Lemma) for l in self.lemmas) or len({l.name for l in self.lemmas})!=len(self.lemmas):
            raise ValueError('invalid lemma catalog')
    def to_data(self): return dict(version=120,lemmas=[l.to_data() for l in self.lemmas])
    @classmethod
    def from_data(cls,d):
        result=cls(tuple(Lemma.from_data(l) for l in d['lemmas']))
        if result.to_data()!=d: raise ValueError('invalid lemma catalog data')
        return result


def audit_premises(lemma,horizon=2):
    """Apply necessity analysis to the engine's own newly declared theorem."""
    rows=[]
    for i,p in enumerate(lemma.premises):
        remaining=lemma.premises[:i]+lemma.premises[i+1:]
        c=discover(remaining,lemma.conclusion,True)
        row=dict(index=i,removed=R.encode(p))
        if c is not None:
            row.update(status='proved_redundant',certificate=c.to_data())
        else:
            probe=counterexample(remaining,lemma.conclusion,horizon)
            row.update(status='necessary_counterexample' if probe['status']=='counterexample' else 'unresolved',
                       probe=probe)
        rows.append(row)
    return rows

class LearningCatalog:
    """Opt-in feedback state: observe checked proofs, then use certified schemes.

    Existing active definitions are retained on each promotion; no worker or
    global hidden mutation. This object is intentionally separate from the
    optional saved deployment library.
    """
    def __init__(self,library=None):
        self.learner=Learner()
        self.active=Library(()) if library is None else library
        self.last_report={}
    def observe(self,program):
        if not self.learner.observe(program): return False
        learned,self.last_report=self.learner.learn()
        available={l.name:l for l in self.active.lemmas}
        for l in learned: available.setdefault(l.name,l)
        self.active=Library(tuple(available.values())[:16])
        return True
    def solve(self,goal,env,grammar=None,**limits):
        from . import synthesis as Y
        if grammar is None: grammar=Y.Grammar(lemmas=self.active.lemmas)
        else:
            available={l.name:l for l in (*grammar.lemmas,*self.active.lemmas)}
            grammar=Y.Grammar(grammar.rules,grammar.macros,tuple(available.values())[:16])
        result=Y.synthesize(goal,env,grammar,**limits)
        if result.program is not None: self.observe(result.program)
        return result
