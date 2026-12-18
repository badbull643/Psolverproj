"""Lift observed arithmetic trees to generators over learned program outputs."""
from collections import Counter
from .b_rebuild import OPS,N,ONE,SCALARS,arithmetic,run,wire,restore


def mine(program):
    """Yield operator contexts of depths one and two. Ports are shared
    when they abstract the same subexpression within the demonstration."""
    if program[0] in OPS:
        for depth in (1,2):
            slots={}
            def visit(p,d):
                if not d or p[0] not in OPS:
                    return ('slot',slots.setdefault(p,len(slots)))
                return (p[0],visit(p[1],d-1),visit(p[2],d-1))
            shape=visit(program,depth)
            yield ('lift',shape,len(slots))
    for child in program[1:]:
        if isinstance(child,tuple): yield from mine(child)


def instantiate(shape,ports):
    if shape[0]=='slot': return ports[shape[1]]
    return (shape[0],*(instantiate(x,ports) for x in shape[1:]))


def induce(bank):
    count=Counter(rule for _,p in bank for rule in set_sorted(mine(p)))
    return tuple(sorted(count,key=lambda r:(r[2],-count[r],r)))


def set_sorted(items):
    return sorted(set(items))


def lift(state,access=True,budget=200000):
    """Specialize learned contexts by evaluating their first observed
    point before building longer columns. On a fit, regenerate the grammar.
    The library is only read from earlier model identifiers."""
    from itertools import product
    trace=[]
    remaining=[row for row,_,_ in state.pending]
    while remaining:
        length=len(remaining[0])
        if any(len(row)!=length for row in remaining): raise ValueError('equal widths required')
        ports=[(p,tuple(i if p==N else p[1] for i in range(3,length))) for p in SCALARS]
        if access:
            cache={}
            for j,model in enumerate(state.bank):
                cache[j]=run(model,state.bank,length,cache)
                ports.append((('read',j,N),cache[j][3:]))
        targets={row[3:]:row for row in remaining}
        first={v[0] for v in targets}
        grammar=induce(state.bank)
        work=0
        found=None
        for rule in grammar:
            _,shape,size=rule
            for args in product(ports,repeat=size):
                work+=1
                def value(p,k):
                    if p[0]=='slot': return args[p[1]][1][k]
                    return arithmetic(p[0],value(p[1],k),value(p[2],k))
                try:
                    if value(shape,0) in first:
                        v=tuple(value(shape,k) for k in range(length-3))
                        if v in targets:
                            row=targets[v]
                            model=(row[:3],instantiate(shape,[arg[0] for arg in args]))
                            if run(model,state.bank,length)==row:
                                found=(row,model,rule)
                                break
                except ZeroDivisionError: pass
                if work>=budget: break
            if found or work>=budget: break
        trace.append((len(state.bank),grammar,work,found))
        state.cost+=work
        if not found: break
        row,model,rule=found
        state.events.append((row,0,len(state.bank),('lift',),work,rule))
        state.bank.append(model)
        state.pending=[r for r in state.pending if r[0]!=row]
        remaining.remove(row)
    return tuple(trace)
