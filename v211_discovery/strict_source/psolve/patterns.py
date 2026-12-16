"""V204 generic B pattern compilation, matching and expression substitution only. No host dispatcher or rule catalogue."""
from .program_kernel import Invalid

class Unbound(Exception):pass


class Mismatch(Exception):pass


def expr(a,wire):
    if isinstance(wire,str) and wire.startswith('$'):
        if len(wire)<2:raise Invalid('empty variable')
        return a.call('logic/var',a.symbol(wire[1:]))
    if isinstance(wire,list):
        if not wire or type(wire[0]) is not str:raise Invalid('expression shape')
        return a.call('logic/app',a.symbol(wire[0]),a.seq(*(expr(a,x) for x in wire[1:])))
    return a.call('logic/literal',a.datum(wire))


def lookup(env,symbol):
    while env.op=='logic/bind':
        prev,k,v=env.args
        if k is symbol:return v
        env=prev
    raise Unbound(symbol.atom)


def match(a,pattern,value,env):
    a.pay('dispatch_unify')
    if pattern.op=='logic/var':
        k,=pattern.args
        try:
            if lookup(env,k) is not value:raise Mismatch()
            return env
        except Unbound:return a.call('logic/bind',env,k,value)
    if pattern.op=='logic/literal':
        if pattern.args[0] is not value:raise Mismatch()
        return env
    if pattern.op!='logic/app':raise Invalid('pattern operation')
    symbol,children=pattern.args
    if value.op!=symbol.atom or len(value.args)!=len(children.args):raise Mismatch()
    for p,v in zip(children.args,value.args):env=match(a,p,v,env)
    return env


def bound(pattern,env):
    if pattern.op=='logic/var':
        try:lookup(env,pattern.args[0]);return True
        except Unbound:return False
    if pattern.op=='logic/literal':return True
    if pattern.op=='logic/app':return all(bound(x,env) for x in pattern.args[1].args)
    if pattern.op=='logic/project':return bound(pattern.args[0],env)
    if pattern.op=='logic/tuple':return all(bound(x,env) for x in pattern.args)
    raise Invalid('expression operation')


def evaluate(a,p,env):
    a.pay('dispatch_expression')
    if p.op=='logic/var':return lookup(env,p.args[0])
    if p.op=='logic/literal':return p.args[0]
    if p.op=='logic/app':return a.call(p.args[0].atom,*(evaluate(a,x,env) for x in p.args[1].args))
    if p.op=='logic/tuple':return a.seq(*(evaluate(a,x,env) for x in p.args))
    if p.op=='logic/project':
        x=evaluate(a,p.args[0],env)
        for j in p.args[1].args:
            a.pay('dispatch_projection');i=j.atom
            if type(i) is not int or not 0<=i<len(x.args):raise Invalid('projection path')
            x=x.args[i]
        return x
    raise Invalid('expression operation')

