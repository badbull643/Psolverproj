"""Authored development-family generator. Draw seed only after source freeze.
Never import this module into the candidate; no results or witnesses in input.
"""
import random
def repeat(n):
    s='x'
    for _ in range(n-1):s='('+s+'+x)'
    return s
def generate(base,seed):
    rng=random.Random(seed);tasks=list(base['tasks'][:3])
    def task(body,hi=100):
        tasks.append(dict(role='transfer',mission=dict(kind='evaluate',schema='psolver-v185',parameters={},term=f'exists(x, integers(0, {hi}), {body})')))
    def draw():
        n=rng.randint(6,8);k=rng.randint(2,3);rhs=(n-k)*rng.randint(24,70)
        return repeat(n),repeat(k),rhs
    a,b,c=draw();task(f'({a}-{b})=={c}')
    a,b,c=draw();task(f'{c}==({a}-{b})')
    a,b,c=draw();j=rng.randint(3,12);task(f'(({a}-{b})+{j})=={c+j}')
    a,b,c=draw();j=rng.randint(3,12);task(f'{c+j}==({j}+({a}-{b}))')
    a,b,c=draw();task(f'({a}-{b})=={c}',10)
    a,b,c=draw();task(f'{a}=={c}+{b}')
    return dict(base,tasks=tasks)
