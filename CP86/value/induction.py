"""Acquire reusable B contexts from successful binary program traces."""
from collections import defaultdict
from itertools import product
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge import Arena, columns, mask


def term(a, program):
    if type(program) is int:
        return a.atom(program)
    x, y = program
    return a.call('nand', term(a, x), term(a, y))


def decompose(root):
    """Distinct proper subterms. A shared child has just one identity."""
    seen = set()
    stack = [root]
    while stack:
        p = stack.pop()
        if p not in seen and p.op == 'nand':
            seen.add(p)
            yield p
            stack.extend(reversed(p.args))


def abstract(a, p, depth):
    slots = {}
    def visit(t, left):
        if left and t.op == 'nand':
            return a.call('nand', *(visit(x, left-1) for x in t.args))
        index = slots.setdefault(t, len(slots))
        return a.call('slot', a.atom(index))
    return visit(p, depth), tuple(slots)


def bind(a, shape, args):
    if shape.op == 'slot':
        i = shape.args[0].atom
        if type(i) is not int or not 0 <= i < len(args):
            raise ValueError('unbound port')
        return args[i]
    if shape.op != 'nand' or len(shape.args) != 2:
        raise ValueError('invalid constructor')
    return a.call('nand', *(bind(a, t, args) for t in shape.args))


def induce(a, demonstrations, meter):
    # Only admit a recurrence when a child and parent exhibit the same
    # context on two distinct source tasks. Record the descending port.
    evidence = defaultdict(dict)
    for goal, program in demonstrations:
        for p in decompose(term(a, program)):
            for depth in (1,2):
                code, args = abstract(a, p, depth)
                meter['abstract'] += 1
                if bind(a, code, args) is not p:
                    raise ValueError('reconstruction')
                for i, child in enumerate(args):
                    if child.op != 'nand':
                        continue
                    inner, source = abstract(a, child, depth)
                    meter['check_child'] += 1
                    if inner is code and bind(a, inner, source) is child:
                        rule = a.call('fold', code, a.atom(len(args)), a.atom(i))
                        evidence[rule].setdefault(goal, p)
    return [(r, sorted(items)) for r,items in evidence.items() if len(items)>=2]


def expand(a, rule, seed, frames, meter):
    """Replay a learned context, recurring only over a strictly shorter tuple."""
    if rule.op != 'fold' or frames.kind != 'tuple':
        raise ValueError('invalid recursion')
    shape, arity, port = rule.args
    k, i = arity.atom, port.atom
    if type(k) is not int or type(i) is not int or not 0 <= i < k:
        raise ValueError('bad call')
    if not frames.args:
        return seed
    head, *tail = frames.args
    if head.kind != 'tuple' or len(head.args) != k-1:
        raise ValueError('bad frame')
    meter['fold'] += 1
    v = expand(a, rule, seed, a.seq(*tail), meter)
    return bind(a, shape, (*head.args[:i], v, *head.args[i:]))


def questions(a,n,demonstrations,meter,log,levels=3):
    """Return the primitive measurements plus up to 128 distinct learned masks."""
    basis = [a.atom(i) for i in range(n)]
    inputs = columns(n)
    bank = dict(zip(inputs,basis))
    rules = induce(a, demonstrations, meter)
    log['rules'] = [[a.pack(r), ids] for r,ids in rules]
    log['accepted'] = []
    # Rotate across rules at each length. Order of source discovery breaks ties.
    for length in range(1,levels+1):
        for j,(r,_) in enumerate(rules):
            count = r.args[1].atom-1
            for k,vals in enumerate(product(basis,repeat=1+count*length)):
                if k>=128:
                    break
                frames = a.seq(*(a.seq(*vals[1+i*count:1+(i+1)*count]) for i in range(length)))
                p = expand(a,r,vals[0],frames,meter)
                z = mask(p,inputs,(1<<(1<<n))-1,meter)
                if z not in bank and len(bank)<n+128:
                    bank[z] = p
                    log['accepted'].append([z,j,length,[x.atom for x in vals]])
                if len(bank)==n+128:
                    break
            if len(bank)==n+128:
                break
        if len(bank)==n+128:
            break
    return [a.call('weight')] + [a.call('overlap', p) for p in bank.values()]
