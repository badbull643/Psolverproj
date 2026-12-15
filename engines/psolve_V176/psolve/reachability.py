"""V170 operational exclusion for the frozen pair of one-threshold names.

A certificate concerns future root menus of the existing evidence controller
from a replayed prefix, not arbitrary mathematical reachability. It uses a
safe ceiling on raw packing bounds of all descendants of the live frontier,
not the assumption that heuristic provisional estimates always decrease.
"""
from fractions import Fraction
from math import ceil
from . import trajectory_preferences as A,preference_learning as L,terms as T,projection as P,bound_composition as B

def requirement(candidate,uniform):
    g,l,r=A.read_name(candidate);ug,ul,ur=A.read_name(uniform)
    if g is None or ug is not None or r!=ul or l==r or g[0]!=('sub',('field',1),('field',3)):
        raise ValueError('unsupported reachability target')
    k=ceil(-g[1])
    return dict(guard=A.read_name(candidate)[0],gap=k)

def packed(mask,edges):
    used=0;out=[]
    for e in edges:
        if e&mask==e and not used&e:out.append(e);used|=e
    return out

def mask_ceiling(mask,edges):
    """Every descendant S subset mask: raw greedy bound(S) <= ceiling.

    For pure pairs, deletion of one vertex changes greedy pair matching
    count by at most one (fixed edge order, one moving used-set discrepancy).
    Hence |S|-greedy_pack(S) is nonincreasing under deletions.

    General hyperedges: a fixed disjoint pack of p edges in mask loses <=d
    edges after deleting d vertices. Every surviving edge intersects some edge
    in the greedy *maximal* descendant pack. Each chosen edge intersects at
    most k of the fixed disjoint edges (k computed on all original mask edges).
    Thus q >= ceil(max(0,p-d)/k) and |S|-q <= |mask|-ceil(p/k).
    """
    active=tuple(e for e in edges if e&mask==e);pack=packed(mask,active);p=len(pack)
    if all(e.bit_count()==2 for e in active):
        k=1;rule='pair_deletion'
    else:
        k=max([1]+[sum(bool(e&f) for f in pack) for e in active]);rule='maximal_pack'
    return dict(mask=mask,pack=pack,k=k,rule=rule,ceiling=mask.bit_count()-(p+k-1)//k,
                active_edges=len(active),intersection_tests=0 if rule=='pair_deletion' else len(active)*p)

def frontier_ceiling(n,edges,best,heap_masks,current):
    """The caller must bind this exact live frontier to a replayed prefix."""
    edges=B.normalized(n,edges)
    if type(best) is not int or not 0<=best<1<<n or P._upper(best,tuple(e for e in edges if e&best==e))!=best.bit_count() or any(e&best==e for e in edges):
        raise ValueError('invalid feasible incumbent')
    masks=tuple(sorted(set(heap_masks)))
    if any(type(m) is not int or not 0<m<1<<n for m in masks):raise ValueError('invalid frontier mask')
    entries=[mask_ceiling(m,edges) for m in masks]
    ceiling=max([best.bit_count(),current]+[a['ceiling'] for a in entries])
    if not 0<=ceiling<=n:raise ValueError('invalid envelope')
    return dict(kind='frontier_descendant_v1',best=best,masks=list(masks),entries=entries,current=current,ceiling=ceiling)

def guard_possible(runtime,candidate,uniform,lower,ceiling):
    """Exact finite T query over a relaxed triangular integer region.

    Existence in this relaxation is NOT a reachable menu witness. Absence
    excludes the only branch in which the two keys differ.
    """
    r=requirement(candidate,uniform)
    if type(lower) is not int or type(ceiling) is not int or not 0<=lower<=ceiling:raise ValueError('invalid region')
    l,u=map(T.var,('_lower','_provisional_upper'))
    q=T.exists(l,T.integers(T.param('_lo'),T.param('_hi')),
        T.exists(u,T.integers(l,T.param('_hi')),L.expression(r['guard'][0],T.wrap((0,l,0,u)))<=T.param('_cut')))
    task,possible=runtime.term(q,{'_lo':lower,'_hi':ceiling,'_cut':r['guard'][1]})
    if possible!=(ceiling-lower>=r['gap']):raise ValueError('foreign abstract reachability')
    return dict(task=task,lower=lower,ceiling=ceiling,required_gap=r['gap'],possible=possible)
