"""V188 semantic transformation building blocks. No task names or answers.
Every candidate is justified from the literal lowered DAG, not examples.
"""
from fractions import Fraction
import itertools, math
from . import lazy_symbolic as S, lazy_reduce as V, program_kernel as K, residual_unified as U
def members(mask):
    while mask:
        b=mask&-mask;yield b.bit_length()-1;mask^=b
def exact(x):return type(x) in (int,bool,Fraction)
def eval_node(e,i,env,memo):
    if i in memo:return memo[i]
    e.m.pay('scalar_instruction')
    o,a=e.nodes[i]
    if o=='lit':z=e.value(i)
    elif o=='slot':z=env[a]
    elif o=='index':z=eval_node(e,a[0],env,memo)[eval_node(e,a[1],env,memo)]
    elif o=='if':z=eval_node(e,a[1] if eval_node(e,a[0],env,memo) else a[2],env,memo)
    else:z=K.fn(o,[eval_node(e,j,env,memo) for j in a])
    memo[i]=z;return z
def factors(e,c):
    return V.VM(e,'count').clause(c)
def scores(e,s):
    return V.VM(e,'count').score_parts(s)
def table(e,i,domains):
    scope=tuple(sorted(e.deps[i]));d=[domains[j] for j in scope];out=[]
    for row in itertools.product(*d):
        e.m.pay('table_row');out.append((row,eval_node(e,i,dict(zip(scope,row)),{})))
    return scope,out
def asint(x):
    if type(x) is not int and type(x) is not bool:raise U.Unsupported('integer affine contract')
    return int(x)
