"""V117: exact arithmetic rules have inspectable witnesses.

The generator uses exact polynomial syntax and the V116 root-bound theorem.
The checker does not call Bounder.limit or the root-bound generator: it
reconstructs coefficients and checks the stated algebraic inequalities.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import math
from . import reasoning as R
from .unbsearch import _polynomial, _co, _fujiwara

def _terms(t,path=()):
    if t.op=='and':
        for i in (0,1): yield from _terms(t.args[i],path+(i,))
    else: yield path,t

def _atom(t,path):
    for i in path:
        if t.op!='and' or type(i) is not int or i not in (0,1): raise ValueError('bad conjunct path')
        t=t.args[i]
    return t

def _coeff(p):
    return tuple(F(c) for c in _co(p))

def _dividend_divisor(t):
    if t.op!='eq': return None
    for l,r in (t.args,t.args[::-1]):
        if l.op=='mod' and r.op=='const' and type(r.args[0]) in (int,F) and r.args[0]==0:
            return tuple(l.args)
    return None

def _degree(t,x,env):
    # Syntactic degree envelope before expansion. Conservative; unsupported
    # powers (including large constant exponents) simply have no witness.
    o,a=t.op,t.args
    if o in ('const','param'): return 0
    if o=='var': return int(a[0]==x)
    if o=='named': return _degree(a[1],x,env)
    if o=='neg': return _degree(a[0],x,env)
    if o in ('add','sub'): return max(_degree(a[0],x,env),_degree(a[1],x,env))
    if o=='mul': return _degree(a[0],x,env)+_degree(a[1],x,env)
    if o=='pow':
        if a[1].op=='const': exponent=a[1].args[0]
        elif a[1].op=='param' or (a[1].op=='var' and a[1].args[0]!=x):
            exponent=env[a[1].args[0]]
        else: raise ValueError('unsupported exponent')
        if type(exponent) not in (int,F) or not 0<=exponent<=64 or int(exponent)!=exponent:
            raise ValueError('unsupported exponent')
        return _degree(a[0],x,env)*int(exponent)
    raise ValueError('unsupported polynomial')

def _poly(t,x,env):
    if _degree(t,x,env)>128: raise ValueError('polynomial degree budget')
    return _polynomial(t,x,env)

def _root_check(coeff,L):
    """Fujiwara: L >= 2 max_i (|a[n-i]/a[n]| / (2 if i=n else 1))^(1/i)."""
    if type(L) is not int or L<0 or not coeff or coeff[-1]==0: return False
    n=len(coeff)-1
    if n==0: return True
    return all(F(L,2)**i >= abs(coeff[n-i]/coeff[n])/(2 if i==n else 1)
               for i in range(1,n+1))

@dataclass(frozen=True,eq=False)
class ArithmeticWitness:
    rule: str
    path: tuple
    coefficients: tuple
    limit: int

    def to_data(self):
        return dict(rule=self.rule,path=list(self.path),coefficients=R.encode(self.coefficients),limit=self.limit)

    @classmethod
    def from_data(cls,d):
        return cls(d['rule'],tuple(d['path']),R.decode(d['coefficients']),d['limit'])

    def verify(self,term,x,env):
        try:
            if type(self.limit) is not int: return False
            a=_atom(term,self.path)
            if self.rule=='affine_comparison':
                if a.op not in ('eq','lt','le'): return False
                p,q=(_poly(z,x,env) for z in a.args)
                c=_coeff(p-q)
                if len(c)!=2 or c[1]==0 or (a.op!='eq' and c[1]<0): return False
                if not R.same(self.coefficients,(c,)): return False
                r=-c[0]/c[1]
                expected=math.ceil(r)-1 if a.op=='lt' else math.floor(r)
                return self.limit==expected
            pair=_dividend_divisor(a)
            if pair is None: return False
            X,M=(_poly(z,x,env) for z in pair)
            xc,mc=_coeff(X),_coeff(M)
            if not X.c: return False
            if self.rule=='constant_dividend_affine_divisor':
                if len(xc)!=1 or len(mc)!=2 or mc[1]==0: return False
                if not R.same(self.coefficients,(xc,mc)): return False
                q=abs(xc[0]); b,slope=mc
                return self.limit==math.floor(max((q-b)/slope,(-q-b)/slope))
            if self.rule=='polynomial_divisibility':
                g=_coeff(M*M-X*X)
                if len(g)<=1 or g[-1]<=0 or not R.same(self.coefficients,(xc,mc,g)): return False
                return _root_check(xc,self.limit) and _root_check(g,self.limit)
            return False
        except (ValueError,TypeError,KeyError,IndexError,AttributeError,ArithmeticError):
            return False

def witnesses(term,x,env):
    for path,a in _terms(term):
        if a.op in ('eq','lt','le'):
            try:
                p,q=(_poly(z,x,env) for z in a.args)
                c=_coeff(p-q)
                if len(c)==2 and c[1] and (c[1]>0 or a.op=='eq'):
                    r=-c[0]/c[1]
                    yield ArithmeticWitness('affine_comparison',path,(c,),math.ceil(r)-1 if a.op=='lt' else math.floor(r))
            except (ValueError,TypeError,KeyError,IndexError,AttributeError,ArithmeticError): pass
        pair=_dividend_divisor(a)
        if pair is None: continue
        try:
            X,M=(_poly(z,x,env) for z in pair)
            if not X.c: continue
            xc,mc=_coeff(X),_coeff(M)
            if len(xc)==1 and len(mc)==2 and mc[1]:
                q=abs(xc[0]); b,slope=mc
                yield ArithmeticWitness('constant_dividend_affine_divisor',path,(xc,mc),
                                        math.floor(max((q-b)/slope,(-q-b)/slope)))
                continue
            g=_coeff(M*M-X*X)
            if len(g)>1 and g[-1]>0:
                yield ArithmeticWitness('polynomial_divisibility',path,(xc,mc,g),max(_fujiwara(g),_fujiwara(xc)))
        except (ValueError,TypeError,KeyError,IndexError,AttributeError,ArithmeticError): pass
