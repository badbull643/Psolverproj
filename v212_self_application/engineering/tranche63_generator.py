"""Developer-authored family, drawn after strict source and generator freeze.
Only literal missions enter candidate. Neither construction parameters nor
generator nor expected outcomes are provided as solver-visible data.
"""
import random
from tranche62_generator import repeat
def generate(base,seed):
    rng=random.Random(seed);tasks=list(base['tasks'][:2])
    def task(role,body,hi=100):
        tasks.append(dict(role=role,mission=dict(kind='evaluate',schema='psolver-v185',parameters={},term=f'exists(x, integers(0, {hi}), {body})')))
    def draw():
        n=rng.randint(6,8);k=rng.randint(2,3);rhs=(n-k)*rng.randint(24,60);j=rng.randint(3,14);return repeat(n),repeat(k),rhs,j
    # A third training episode can promote a genuinely checked composition.
    a,b,c,j=draw();task('train',f'(({a}-{b})+{j})=={c+j}')
    a,b,c,j=draw();task('validate',f'{c+j}==({j}+({a}-{b}))')
    # Compound closed region on open side, and on the opposite side.
    a,b,c,j=draw();k=rng.randint(2,9);task('transfer',f'(({a}-{b})+({j}+{k}))=={c+j+k}')
    a,b,c,j=draw();k=rng.randint(2,9);task('transfer',f'(({c+j+k}+2)-{k+2})==(({a}-{b})+{j})')
    # Changed orientation with literal offset; then original degree of freedom
    # (without offset) and a bounded-negative version of a composed family.
    a,b,c,j=draw();task('transfer',f'({j}+({a}-{b}))=={c+j}')
    a,b,c,j=draw();task('transfer',f'{c}==({a}-{b})')
    a,b,c,j=draw();task('transfer',f'(({a}-{b})+{j})=={c+j}',10)
    return dict(base,tasks=tasks)
