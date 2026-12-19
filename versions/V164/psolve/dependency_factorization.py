"""V155: finite lexical dependency factorization, with exact expansion.

Discover observed access expressions from ordinary T trees. A free input
read is a variable/parameter followed by zero or more literal integer
indices. Use a symbolic finite antichain query to remove redundant
longer accesses, then abstract them with fresh variables. The checker
independently expands the abstraction with T.substitute_many and requires
exact original syntax, not sample equality.

The abstraction is a proof object, NOT eagerly evaluated or used to
rewrite the source computation. Runtime keys project only exact tuples
with valid indices; guards fall back to full keys or no key. Original
codegen, lazy behavior and proof kernels remain unchanged.
"""
from collections import Counter
import time
from . import terms as T,reasoning as R,task_population as Q,shared_evaluator as E

def access(t,bound):
    """Return maximal literal-index path from a lexical free input."""
    path=[]
    while t.op=='index':
        b,i=t.args
        if i.op!='const' or type(i.args[0]) is not int:return None
        path.append(i.args[0]);t=b
    if t.op=='param' or t.op=='var' and t.args[0] not in bound:
        return (t.op,t.args[0],tuple(reversed(path)))
    return None

def visit(t,bound,replace):
    """Capture-aware traversal; binder declaration is not an input read."""
    if not isinstance(t,T.Node):return t
    a=access(t,bound)
    if a is not None:return replace(t,a)
    if t.op in T.BINDERS or t.op=='byscore':
        v,d,*body=t.args
        return T.Node(t.op,v,visit(d,bound,replace),*(visit(x,bound|{v.args[0]},replace) for x in body))
    return T.Node(t.op,*(visit(x,bound,replace) for x in t.args))

def prefix(a,b):
    return a[:2]==b[:2] and len(a[2])<=len(b[2]) and a[2]==b[2][:len(a[2])]

def minimal_query():
    x,y=T.var('_access'),T.var('_prefix')
    paths=T.param('paths');edges=T.param('prefixes')
    return T.setof(x,paths,~T.exists(y,paths,T.member(T.wrap((y,x)),edges)))

def project_term(kind,name,path):
    t=T.var(name) if kind=='var' else T.param(name)
    for i in path:t=t[i]
    return t

def check(record):
    """Independent certificate verification: exact source expansion and
    fresh, complete slot coverage. No assumption from cost or recurrence.
    Checker need not trust candidate discovery or its minimization.
    """
    if type(record) is not tuple or len(record)!=4:raise ValueError('bad factor certificate')
    label,wire,slots,body=record
    if label!='dependency_factor_'+Q.digest((wire,slots,body)):raise ValueError('factor identity')
    orig,template=R.decode(wire),R.decode(body)
    if not E.pure(orig) or not E.pure(template) or Q.term_data(orig)!=wire or Q.term_data(template)!=body:raise ValueError('factor syntax')
    if type(slots) is not tuple or not slots:raise ValueError('empty slots')
    source_names=T.names(orig);repl={};reads=set()
    fv,ps=E.inputs(orig)
    for s in slots:
        if type(s) is not tuple or len(s)!=4:raise ValueError('slot shape')
        symbol,kind,name,path=s
        if type(symbol) is not str or not symbol.isidentifier() or symbol in source_names or symbol in repl:raise ValueError('slot freshness')
        if kind not in ('var','param') or name not in (fv if kind=='var' else ps) or type(path) is not tuple or any(type(i) is not int for i in path):raise ValueError('slot access')
        a=(kind,name,path)
        if a in reads:raise ValueError('duplicate access')
        reads.add(a);repl[symbol]=project_term(*a)
    if not any(a[2] for a in reads):raise ValueError('no projection')
    if T.free_vars(template)!=set(repl) or any(x.op=='param' for x in T.walk(template)):raise ValueError('incomplete abstraction')
    # The original has no slot symbols. Thus expansion must be exact, and
    # any projected inputs captured in a binder would fail the comparison.
    if Q.term_data(T.substitute_many(template,repl))!=wire:raise ValueError('nonexact expansion')
    return record

def discover(t,max_paths=64,max_nodes=2048):
    """Return certificate and finite symbolic discovery relation, or None.
    Bounded supplied access grammar, not arbitrary semantic optimization.
    """
    if not E.pure(t) or sum(1 for _ in T.walk(t))>max_nodes:return None,None
    uses=set()
    def observe(u,a):uses.add(a);return u
    visit(t,frozenset(),observe)
    if len(uses)>max_paths or not any(a[2] for a in uses):return None,None
    # Whole-object or shorter-prefix reads dominate their descendants.
    edges=frozenset((a,b) for a in uses for b in uses if a!=b and prefix(a,b))
    minimal=T.fast(minimal_query())({'paths':frozenset(uses),'prefixes':edges})
    direct=frozenset(b for b in uses if not any(a!=b and prefix(a,b) for a in uses))
    if minimal!=direct:raise ValueError('symbolic dependency cover mismatch')
    if not any(a[2] for a in minimal):return None,None
    used=T.names(t);slots=tuple((T.fresh_name(used,'_factor'),*a) for a in sorted(minimal))
    by_access={s[1:]:s[0] for s in slots}
    def abstract(u,a):
        p=next(b for b in minimal if prefix(b,a))
        v=T.var(by_access[p])
        for i in a[2][len(p[2]):]:v=v[i]
        return v
    source=Q.term_data(t);body=Q.term_data(visit(t,frozenset(),abstract))
    cert=('dependency_factor_'+Q.digest((source,slots,body)),source,slots,body)
    check(cert)
    evidence=(tuple(sorted(uses)),tuple(sorted(edges)),tuple(sorted(minimal)))
    return cert,evidence

def replay(cert,evidence):
    """Replay the recorded ordinary term decision and exact expansion."""
    check(cert);uses,edges,selected=evidence
    if frozenset(edges)!=frozenset((a,b) for a in uses for b in uses if a!=b and prefix(a,b)):raise ValueError('prefix evidence mismatch')
    got=T.fast(minimal_query())({'paths':frozenset(uses),'prefixes':frozenset(edges)})
    if got!=frozenset(selected) or got!=frozenset(s[1:] for s in cert[2]):raise ValueError('factor decision mismatch')
    rebuilt,ev=discover(R.decode(cert[1]),max_paths=max(64,len(uses)),max_nodes=sum(1 for _ in T.walk(R.decode(cert[1]))))
    if rebuilt!=cert or ev!=evidence:raise ValueError('factor discovery replay')
    return cert

def plan(cert):
    """Convert checked portable slot expressions to argument positions."""
    check(cert);fv,ps=E.inputs(R.decode(cert[1]))
    positions={('var',v):i for i,v in enumerate(fv)}
    positions.update({('param',p):len(fv)+i for i,p in enumerate(ps)})
    return tuple((positions[(kind,name)],path) for _,kind,name,path in cert[2])

def project(spec,args):
    """No eager source evaluation: exact tuple access is side-effect-free.
    Return None if any speculative path is invalid. In that case the
    caller must execute original source with whole-key or unkeyed guard.
    """
    out=[]
    for i,path in spec:
        v=args[i]
        for k in path:
            if type(v) is not tuple or not -len(v)<=k<len(v):return None
            v=v[k]
        out.append(v)
    return tuple(out)
