"""V121: certified equality, congruence, learned representations and cost queries.

All algebraic identities use V120's exact polynomial representation. Learning,
orientation, and search are not trusted by replay.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product
from collections import Counter
import json, math
from . import terms as T, reasoning as R, lemmas as L, spaces as S
canonical=L.canonical
COMPARISONS=('eq','ne','le','lt')
NUMERIC=('const','var','param','add','sub','mul','neg')

def eqpoly(t,holes=False):
    if not isinstance(t,T.Node) or t.op!='eq' or len(t.args)!=2: raise ValueError('numeric equality required')
    return L.add(L.poly(t.args[1],holes),L.poly(t.args[0],holes),-1)

def comparison(t):
    if not isinstance(t,T.Node) or t.op not in COMPARISONS or len(t.args)!=2: raise ValueError('numeric comparison required')
    for a in t.args: L.poly(a)

@dataclass(frozen=True,eq=False)
class Certificate:
    multipliers:tuple
    def to_data(self): return dict(multipliers=R.encode(self.multipliers))
    @classmethod
    def from_data(cls,d):
        c=cls(R.decode(d['multipliers']))
        if c.to_data()!=d: raise ValueError('noncanonical equation certificate')
        return c
    def verify(self,premises,equation,holes=False):
        try:
            if type(self.multipliers) is not tuple or len(self.multipliers)!=len(premises) or len(premises)>4: return False
            total={}
            for p,m in zip(premises,self.multipliers):
                total=L.add(total,L.mul(eqpoly(p,holes),L.poly(m,holes)))
            return total==eqpoly(equation,holes)
        except (ValueError,TypeError,IndexError,AttributeError,ArithmeticError): return False

def discover(premises,equation,holes=False):
    """Exact ideal witnesses: constant span, then one polynomial quotient."""
    if len(premises)>4:return None
    target=eqpoly(equation,holes); cols=tuple(eqpoly(p,holes) for p in premises)
    for n in range(len(cols)+1):
        for ix in combinations(range(len(cols)),n):
            weights=L.linear_solution([cols[i] for i in ix],target)
            if weights is None: continue
            w=[T.wrap(0)]*len(cols)
            for i,v in zip(ix,weights):w[i]=T.wrap(v)
            c=Certificate(tuple(w))
            if c.verify(premises,equation,holes): return c
    for i,p in enumerate(cols):
        q=L.quotient(target,p)
        if q is None:continue
        w=[T.wrap(0)]*len(cols);w[i]=L.from_poly(q)
        c=Certificate(tuple(w))
        if c.verify(premises,equation,holes):return c
    return None

def membership_symbol(t):
    """Only a membership in a declared integer space supplies a numeric sort.

    The term evaluator's integer-space membership enforces exact integer values.
    Arbitrary object sets, real domains, and inferred numeric-looking strings
    do not establish this sort.
    """
    if isinstance(t,T.Node) and t.op=='member' and len(t.args)==2:
        a,d=t.args
        if isinstance(a,T.Node) and a.op in ('var','param') and len(a.args)==1 and type(a.args[0]) is str and a.args[0] and isinstance(d,T.Node) and d.op=='dom_integers' and len(d.args)==2:
            return (a.op,a.args[0])
    return None

def sorts_from_links(declared,facts,links):
    out=set(declared)
    for i in links:
        if type(i) is not int or not 0<=i<len(facts):raise ValueError('invalid sort link')
        s=membership_symbol(facts[i])
        if s is None:raise ValueError('sort evidence is not integer membership')
        out.add(s)
    return out

def sort_links(declared,facts,terms):
    required=set(L.symbols(terms))-set(declared); links=[]
    for i,t in enumerate(facts):
        s=membership_symbol(t)
        if s in required:
            required.remove(s);links.append(i)
    if required:raise ValueError('missing exact-rational sort evidence')
    return tuple(links)

def _refs(facts,indices):
    if type(indices) is not tuple or any(type(i) is not int or not 0<=i<len(facts) for i in indices):raise ValueError('bad premise references')
    return tuple(facts[i] for i in indices)

def make_equation(declared,facts,equation,indices,cert=None):
    from . import obligations as O
    ps=_refs(facts,indices)
    cert=discover(ps,equation) if cert is None else cert
    if cert is None or not cert.verify(ps,equation):raise ValueError('unproved equality')
    links=sort_links(declared,facts,(*ps,equation,*cert.multipliers))
    refs=indices+links
    return equation,O.Step('equation',refs[0] if refs else None,(equation,canonical(cert.to_data()),len(indices)),refs)

def prove(premises,equation,context=None):
    from . import obligations as O
    if context is None: context=O.FactContext(premises,L.symbols((*premises,equation)))
    context.validate()
    facts=context.assumptions
    try:
        indices=tuple(next(i for i,f in enumerate(facts) if R.same(f,p)) for p in premises)
        _,step=make_equation(context.numeric_symbols,facts,equation,indices)
    except (ValueError,StopIteration): return None
    return O.Program(context,(step,),len(facts))

def cost(t): return sum(1 for _ in T.walk(t))

def profile(t):
    counts=Counter(u.args[0] for u in T.walk(t) if u.op=='hole')
    return cost(t),counts

def decreases(a,b):
    """True iff this simple sufficient size inequality holds for all fillings."""
    ca,aa=profile(a);cb,bb=profile(b)
    return ca>cb and all(bb[h]<=aa[h] for h in bb)

def at(t,path):
    if type(path) is not tuple or not path:raise ValueError('rewrite site must be a proper numeric subtree')
    comparison(t)
    current=t
    for i in path:
        if type(i) is not int or not 0<=i<len(current.args) or not isinstance(current.args[i],T.Node):raise ValueError('invalid rewrite path')
        current=current.args[i]
    L.poly(current)
    return current

def replace_at(t,path,replacement):
    at(t,path); L.poly(replacement)
    def go(u,p):
        if not p:return replacement
        i=p[0];args=list(u.args);args[i]=go(args[i],p[1:]);return T.Node(u.op,*args)
    out=go(t,path);comparison(out);return out

def sites(facts):
    rows=[]
    for i,t in enumerate(facts):
        try: comparison(t)
        except ValueError:continue
        def go(u,p):
            rows.append((i,p))
            for j,a in enumerate(u.args):
                if isinstance(a,T.Node):go(a,p+(j,))
        for j,a in enumerate(t.args):go(a,(j,))
    if len(rows)>4096:raise S.SearchIncomplete('rewrite site budget')
    return tuple(rows)

def make_rewrite(declared,facts,source,path,equation,indices=(),certificate=None,explicit=False):
    from . import obligations as O
    t,=_refs(facts,(source,)); before=at(t,path)
    eqpoly(equation)
    if not R.same(before,equation.args[0]):raise ValueError('equality does not match selected occurrence')
    out=replace_at(t,path,equation.args[1])
    ps=_refs(facts,indices)
    if explicit:
        if len(ps)!=1 or ps[0].op!='eq' or not (R.same(ps[0],equation) or R.same(ps[0],equation.args[1]==equation.args[0])):
            raise ValueError('missing equality fact')
        data=None; mult=()
    else:
        if certificate is None or not certificate.verify(ps,equation):raise ValueError('invalid rewrite identity')
        data=canonical(certificate.to_data());mult=certificate.multipliers
    links=sort_links(declared,facts,(t,out,*ps,equation,*mult))
    refs=(source,)+indices+links
    return out,O.Step('rewrite',source,(path,equation,data,len(indices)),refs)

def checked_step(context,facts,step):
    """Replay from the actual linked premises, with no catalog or discovery."""
    try:
        refs=step.premises; _refs(facts,refs)
        declared=context.numeric_symbols
        if step.operation=='algebra_typed':
            if len(step.arguments)!=3 or not refs or type(step.source) is not int or step.source!=refs[0]:raise ValueError('bad typed arithmetic step')
            conclusion,data,n=step.arguments
            if type(n) is not int or not 1<=n<=min(4,len(refs)):raise ValueError('bad arithmetic arity')
            ps=_refs(facts,refs[:n]);cert=L.Certificate.from_data(json.loads(data))
            if not cert.verify(ps,conclusion):raise ValueError('false typed arithmetic certificate')
            if not L.checked_sorts(ps,conclusion,cert,sorts_from_links(declared,facts,refs[n:])):raise ValueError('missing arithmetic sort link')
            return conclusion
        if step.operation=='equation':
            if len(step.arguments)!=3 or (refs and type(step.source) is not int) or (not refs and step.source is not None) or step.source!=(refs[0] if refs else None):raise ValueError('bad equality step')
            eq,data,n=step.arguments
            if type(n) is not int or not 0<=n<=min(4,len(refs)):raise ValueError('bad equation arity')
            ps=_refs(facts,refs[:n]); cert=Certificate.from_data(json.loads(data))
            if not cert.verify(ps,eq):raise ValueError('false equation certificate')
            if not set(L.symbols((*ps,eq,*cert.multipliers)))<=sorts_from_links(declared,facts,refs[n:]):raise ValueError('missing equation sort link')
            return eq
        if step.operation=='rewrite':
            if len(step.arguments)!=4 or not refs or type(step.source) is not int or step.source!=refs[0]:raise ValueError('bad rewrite step')
            path,eq,data,n=step.arguments
            if type(n) is not int or not 0<=n<=min(4,len(refs)-1):raise ValueError('bad rewrite arity')
            t=facts[step.source]; before=at(t,path);eqpoly(eq)
            if not R.same(before,eq.args[0]):raise ValueError('wrong rewrite occurrence')
            out=replace_at(t,path,eq.args[1]);ps=_refs(facts,refs[1:n+1]);mult=()
            if data is None:
                if n!=1 or not (R.same(ps[0],eq) or R.same(ps[0],eq.args[1]==eq.args[0])):raise ValueError('unlinked equality')
            else:
                cert=Certificate.from_data(json.loads(data));mult=cert.multipliers
                if not cert.verify(ps,eq):raise ValueError('false rewrite identity')
            if not set(L.symbols((t,out,*ps,eq,*mult)))<=sorts_from_links(declared,facts,refs[n+1:]):raise ValueError('missing rewrite sort link')
            return out
        raise ValueError('unknown equality operation')
    except (TypeError,IndexError,KeyError,AttributeError,ArithmeticError) as e:raise ValueError('malformed equality proof') from e

@dataclass(frozen=True,eq=False)
class Scheme:
    premises:tuple
    equation:T.Node
    certificate:Certificate
    def __post_init__(self):
        if type(self.premises) is not tuple or not self.certificate.verify(self.premises,self.equation,True):raise ValueError('unproved equation scheme')
        terms=(*self.premises,self.equation,*self.certificate.multipliers)
        if any(u.op in ('var','param') for t in terms for u in T.walk(t)):raise ValueError('unquantified atom in scheme')
        holes=set().union(*(L.hole_ids(t) for t in (*self.premises,self.equation)))
        if not holes or not set().union(*(L.hole_ids(t) for t in self.certificate.multipliers))<=holes:raise ValueError('unbound equation metavariable')
        if not self.directions('explore'):raise ValueError('no bindable rewrite direction')
    def directions(self,mode):
        a,b=self.equation.args
        known=set().union(*(L.hole_ids(p) for p in self.premises))
        ids=set().union(*(L.hole_ids(t) for t in (a,b,*self.certificate.multipliers)))
        return tuple(i for i,(x,y) in enumerate(((a,b),(b,a))) if ids<=known|L.hole_ids(x) and (mode=='explore' or decreases(x,y)))
    def core(self):return dict(sort='exact_rational',premises=R.encode(self.premises),equation=R.encode(self.equation),certificate=self.certificate.to_data())
    @property
    def name(self):return 'rewrite_'+sha256(canonical(self.core()).encode()).hexdigest()[:16]
    def applicability(self,mode='simplify'):
        p=T.var('_rewrite_operand');slot=T.var('_slot');d=T.param('descriptors')
        eqs=T.setof(slot,T.integers(0,T.card(d)-1),d[slot][0]=='eq')
        domain=T.tuples(T.param('sites'),T.wrap(tuple(self.directions(mode))),*(eqs for _ in self.premises))
        return T.setof(p,domain,T.Node('rewrite_legal',T.wrap(canonical(self.core())),T.param('fact_keys'),T.param('numeric_symbols'),p))
    def to_data(self):
        return dict(name=self.name,core=self.core(),simplifying_directions=list(self.directions('simplify')),applicability=R.encode(self.applicability()))
    @classmethod
    def from_core(cls,d):
        s=cls(R.decode(d['premises']),R.decode(d['equation']),Certificate.from_data(d['certificate']))
        if s.core()!=d:raise ValueError('inconsistent equation core')
        return s
    @classmethod
    def from_data(cls,d):
        s=cls.from_core(d['core'])
        if s.to_data()!=d:raise ValueError('inconsistent equation declaration')
        return s
    def instantiate(self,before,ps,direction):
        if type(direction) is not int or direction not in self.directions('explore') or len(ps)!=len(self.premises):raise ValueError('unbound rewrite direction')
        left,right=self.equation.args[direction],self.equation.args[1-direction]; binding={}
        if not L.match(left,before,binding) or not all(L.match(p,a,binding) for p,a in zip(self.premises,ps)):raise ValueError('rewrite pattern mismatch')
        eq=before==L.replace(right,binding)
        cert=Certificate(tuple(L.replace(m,binding) if direction==0 else -L.replace(m,binding) for m in self.certificate.multipliers))
        if not cert.verify(ps,eq):raise ValueError('unproved rewrite instance')
        return eq,cert

@lru_cache(maxsize=256)
def from_json(data):return Scheme.from_core(json.loads(data))
@lru_cache(maxsize=512)
def compiled(data,mode):return T.fast(from_json(data).applicability(mode))

def rewrite_action(s,declared,facts,source,path,direction,indices,mode):
    if direction not in s.directions(mode):raise ValueError('disabled rewrite orientation')
    before=at(facts[source],path);eq,c=s.instantiate(before,_refs(facts,indices),direction)
    if mode=='simplify' and cost(eq.args[1])>=cost(before):raise ValueError('nondecreasing rewrite')
    return make_rewrite(declared,facts,source,path,eq,indices,c)

def rewrite_legal(data,keys,declared,operand):
    try:
        (source,path),direction,*ix=operand
        facts=tuple(R.decode(json.loads(k)) for k in keys)
        rewrite_action(from_json(data),declared,facts,source,path,direction,tuple(ix),'explore')
        return True
    except (ValueError,TypeError,IndexError,KeyError,AttributeError,ArithmeticError):return False

def choices(s,descriptors,keys,declared,sites_,mode):
    eqs=sum(d[0]=='eq' for d in descriptors)
    if len(sites_)*len(s.directions(mode))*eqs**len(s.premises)>16384:raise S.SearchIncomplete('rewrite operand tuple budget')
    rows=compiled(canonical(s.core()),mode)({'descriptors':descriptors,'fact_keys':keys,'numeric_symbols':declared,'sites':sites_})
    return tuple((site[0],site[1],direction,*ix) for site,direction,*ix in sorted(rows))

def explicit_choices(declared,facts,sites_,mode):
    eqs=[i for i,t in enumerate(facts) if t.op=='eq']
    if len(sites_)*len(eqs)*2>16384:raise S.SearchIncomplete('congruence operand budget')
    for source,path in sites_:
        before=at(facts[source],path)
        for i in eqs:
            fact=facts[i]
            try:eqpoly(fact)
            except ValueError:continue
            for d in (0,1):
                a,b=fact.args[d],fact.args[1-d]
                if not R.same(before,a) or R.same(a,b) or (mode=='simplify' and cost(b)>=cost(a)):continue
                try:make_rewrite(declared,facts,source,path,a==b,(i,),explicit=True)
                except ValueError:continue
                yield source,path,d,i

def equation_choices(declared,facts,equations):
    eqs=[i for i,t in enumerate(facts) if t.op=='eq']
    count=sum(math.comb(len(eqs),n) for n in range(min(4,len(eqs))+1))
    if count*len(equations)>16384:raise S.SearchIncomplete('equation premise combination budget')
    for j,e in enumerate(equations):
        if any(R.same(e,t) for t in facts):continue
        for n in range(min(4,len(eqs))+1):
            found=False
            for ix in combinations(eqs,n):
                try:make_equation(declared,facts,e,ix)
                except ValueError:continue
                yield j,*ix
                found=True;break
            if found:break

def antiunify(rows):
    """The V120 anti-unifier now shares its traversal with equality schemes."""
    return L.antiunify(rows,eqpoly,('eq',))

class Learner:
    def __init__(self):self.examples={}
    def observe(self,program):
        from . import obligations as O
        if not isinstance(program.obligation,O.FactContext):return False
        eq=program.run();ps=program.obligation.assumptions
        if len(ps)>4:return False
        try:
            for p in (*ps,eq):eqpoly(p)
            if not set(L.symbols((*ps,eq)))<=set(program.obligation.numeric_symbols):return False
        except ValueError:return False
        if R.same(*eq.args) or any(R.same(p,eq) for p in ps):return False
        def unoriented(t):
            a,b=sorted(t.args,key=lambda x:canonical(R.encode(x)))
            return a==b
        key=sha256(canonical(R.encode(tuple(sorted((unoriented(p) for p in ps),key=lambda t:canonical(R.encode(t))))+(unoriented(eq),))).encode()).hexdigest()
        if key in self.examples:return False
        self.examples[key]=(ps+(eq,),program);return True
    def learn(self,max_pairs=128):
        found={}; reports=[]; attempts=0;truncated=False
        for (ka,(a,_)),(kb,(b,_)) in combinations(self.examples.items(),2):
            if len(a)!=len(b):continue
            if attempts>=max_pairs:truncated=True;break
            attempts+=1
            report=dict(examples=[ka,kb],status='unsupported');tested=[]
            for order in permutations(range(len(b)-1)):
                try:
                    row=antiunify((a,tuple(b[i] for i in order)+(b[-1],)))
                    ps,eq=row[:-1],row[-1];report=dict(examples=[ka,kb],candidate=R.encode(row),alignment=list(order))
                    c=discover(ps,eq,True)
                    if c is None:
                        report.update(status='unproved',probe=L.counterexample(ps,eq));tested.append(report);continue
                    rule=Scheme(ps,eq,c)
                    # Joint abstraction has source bindings by construction; the
                    # universal certificate, not examples, certifies the scheme.
                    found[rule.name]=rule;report.update(status='certified',scheme=rule.name,directions=list(rule.directions('simplify')))
                    tested.append(report);break
                except (ValueError,TypeError,ArithmeticError) as e:
                    report.update(status='unsupported',reason=str(e));tested.append(report)
            report=dict(tested[-1]);report['alignments_tried']=len(tested);reports.append(report)
        return tuple(found.values())[:16],dict(observations=len(self.examples),pairs=attempts,truncated=truncated or len(found)>16,candidates=reports)

@dataclass(frozen=True)
class Library:
    schemes:tuple
    def __post_init__(self):
        if type(self.schemes) is not tuple or len(self.schemes)>16 or any(not isinstance(s,Scheme) for s in self.schemes) or len({s.name for s in self.schemes})!=len(self.schemes):raise ValueError('invalid representation catalog')
    def to_data(self):return dict(version=121,schemes=[s.to_data() for s in self.schemes])
    @classmethod
    def from_data(cls,d):
        l=cls(tuple(Scheme.from_data(s) for s in d['schemes']))
        if l.to_data()!=d:raise ValueError('inconsistent representation catalog')
        return l

def best_form(original,state):
    from . import synthesis as Y
    declared=Y._context(state.context_key).numeric_symbols
    rows=[]
    for i,t in enumerate(state.facts):
        if t.op!='eq' or len(t.args)!=2 or not R.same(t.args[0],original):continue
        try:
            eqpoly(t);sort_links(declared,state.facts,(t,))
        except ValueError:continue
        rows.append((cost(t.args[1]),canonical(R.encode(t.args[1])),i,t.args[1]))
    return min(rows,key=lambda r:r[:3]) if rows else None

def representation_cost(original_data,item):
    original=R.decode(json.loads(original_data));row=best_form(original,item[1])
    return row[0] if row is not None else 1000000

def optimize(original,context,grammar,max_depth=4,max_states=512):
    """Ordinary minimum over the legal proof-program space, then witness replay.

    Cost is numeric expression node count. Budget exhaustion is not optimality.
    """
    from . import synthesis as Y
    from dataclasses import replace
    from .evaluate import witness_term
    L.poly(original);context.validate()
    seed=original==original
    eqs=grammar.equations if any(R.same(t,seed) for t in grammar.equations) else grammar.equations+(seed,)
    g=replace(grammar,equations=eqs)
    p=T.var('_representation_program')
    domain=T.Node('dom_proof_programs',T.wrap(canonical(context.to_data())),T.wrap(canonical(g.to_data())),T.wrap(max_depth),T.wrap(max_states))
    score=T.Node('representation_cost',T.wrap(canonical(R.encode(original))),p)
    minimum=T.minimum(p,domain,score,score<1000000)
    report=dict(original=R.encode(original),initial_cost=cost(original),minimum_query=R.encode(minimum))
    try: best=T.fast(minimum)({})
    except S.SearchIncomplete as e:return dict(report,status='budget_exhausted',reason=str(e))
    if best is None:return dict(report,status='no_typed_representation_within_depth')
    witness=T.exists(p,domain,score==best)
    answer=witness_term(witness,{})
    if not answer['value']:raise ValueError('minimum has no witness')
    path,state=answer['witness'];state=Y.replay_path(context,path,g);row=best_form(original,state)
    if row is None or row[0]!=best:raise ValueError('representation witness mismatch')
    program=Y._program(context,state,row[2]);eq=program.run()
    if not R.same(eq,original==row[3]):raise ValueError('representation proof mismatch')
    # If the selected equality was just a logical fact and required inferred
    # sorts, attach a checked identity step with the actual sort evidence.
    if not set(L.symbols((eq,)))<=set(context.numeric_symbols) and (not program.steps or program.steps[-1].operation not in ('equation','rewrite')):
        from . import obligations as O
        from dataclasses import replace as dc_replace
        _,typed=make_equation(context.numeric_symbols,state.facts,eq,(row[2],),Certificate((T.wrap(1),)))
        typed_state=dc_replace(state,facts=state.facts+(eq,),steps=state.steps+(typed,))
        program=Y._program(context,typed_state,len(state.facts))
        if not R.same(program.run(),eq):raise ValueError('typed representation proof mismatch')
    return dict(report,status='proved_minimum_within_depth',cost=best,form=R.encode(row[3]),witness_query=R.encode(witness),path=R.encode(path),program=program.to_data(),stats=dict(witness_checked=answer['checked']))


class LearningCatalog:
    """Explicit feedback loop across separate proof/representation sessions."""
    def __init__(self,library=None):
        self.learner=Learner();self.active=Library(()) if library is None else library;self.last_report={}
    def observe(self,program):
        if not self.learner.observe(program):return False
        learned,self.last_report=self.learner.learn()
        active={r.name:r for r in (*self.active.schemes,*learned)}
        self.active=Library(tuple(active.values())[:16]);return True
    def optimize(self,original,context,grammar=None,**limits):
        from . import synthesis as Y,obligations as O
        from dataclasses import replace
        grammar=Y.Grammar() if grammar is None else grammar
        active={r.name:r for r in (*grammar.rewrites,*self.active.schemes)}
        result=optimize(original,context,replace(grammar,rewrites=tuple(active.values())[:16]),**limits)
        if result.get('program') is not None:self.observe(O.Program.from_data(result['program']))
        return result
