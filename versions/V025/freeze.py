import itertools as it,json,random
from pathlib import Path
root=Path(__file__).parent
R=random.Random(2501)
cases=[]
def add(name,domain,description,A,B):
    A=sorted(set(map(tuple,A))); B=sorted(set(map(tuple,B)))
    cases.append(dict(id=name,domain=domain,description=description,A=A,B=B))
def take(xs,n):
    xs=sorted(set(xs)); return R.sample(xs,min(n,len(xs)))
add('progressions','algebra','Triples in arithmetic progression versus nonprogressions',[(x,y,2*y-x) for x in range(-2,3) for y in range(-2,3)],take([p for p in it.product(range(-3,4),repeat=3) if p[0]+p[2]!=2*p[1]],12))
add('interval','order','Integers in [0,4] versus outside',[ (x,) for x in range(5)],[(-2,),(-1,),(5,),(6,)])
for p in [2,3]:
    add(f'sum_mod{p}','number theory',f'Integer pairs with x+y divisible by {p} versus nondivisible',[(x,y) for x,y in it.product(range(7),repeat=2) if (x+y)%p==0],take([(x,y) for x,y in it.product(range(7),repeat=2) if (x+y)%p],16))
add('parabola','algebra','Points on y=x² versus off curve',[(x,x*x) for x in range(-3,4)],[(0,6),(0,2),(1,7),(2,0),(3,10),(-1,1+6)])
add('circle','geometry','Integer points on radius-five circle versus off circle',[(x,y) for x,y in it.product(range(-5,6),repeat=2) if x*x+y*y==25],[(0,0),(1,0),(0,1),(3,0),(4,0),(6,0),(4,4),(1,2)])
add('collinearity','geometry','Two vectors with common origin and dependent directions versus nonzero determinant',[(x,y,k*x,k*y) for (x,y) in it.product(range(-1,2),repeat=2) for k in [-1,0,1]],[(1,0,0,1),(1,1,1,-1),(1,0,0,6),(1,2,2,1),(1,1,0,1),(-1,1,1,1)])
edges=list(it.combinations(range(4),2)); A=[]
for bits in it.product([0,1],repeat=6):
    d=[0]*4
    for (i,j),b in zip(edges,bits): d[i]+=b; d[j]+=b
    A.append(tuple(d))
add('handshake','combinatorics','Degree vectors of simple four-vertex graphs versus odd degree sums',A,take([p for p in it.product(range(4),repeat=4) if sum(p)%2],16))
add('occupancy','combinatorics','Four hole occupancies totaling five versus all at most one',[p for p in it.product(range(6),repeat=4) if sum(p)==5],list(it.product([0,1],repeat=4)))
add('mixed_order_mod','number theory','Multiples of six in [0,12] versus one external and one internal nonmember',[(x,) for x in [0,6,12]],[(-6,),(3,)])
add('mixed_moduli','number theory','Multiples of six versus points violating different divisibilities',[(x,) for x in [0,6,12]],[(2,),(3,),(8,),(9,)])
add('cubic','algebra','Points on y=x³ versus off curve',[(x,x**3) for x in range(-4,5)],[(0,6),(0,12),(1,7),(2,2)])
for p in [5,7]:
    add(f'new_prime{p}','number theory',f'Multiples of {p} versus internal nonmembers',[(p*x,) for x in range(7)],[(p+1,),(2*p+2,),(3*p-1,)])
add('prime_power','number theory','Multiples of four versus internal integers equal to two mod four',[(4*x,) for x in range(5)],[(2,),(6,),(10,)])
add('overlap_control','control','Overlapping source and counterexample observations',[(0,),(1,),(2,)],[(1,),(3,)])
# All squared side lengths of two opposite orientations agree. The underlying orientation task is valid; this anchor is inadequate.
add('orientation_anchor','geometry','Squared side lengths only: opposite orientations of same triangles',[(9,16,25),(1,1,2),(4,4,8)],[(9,16,25),(1,1,2),(4,4,8)])
(root/'protocol.json').write_text(json.dumps(dict(seed=2501,menu=['affine','halfspace','mod2','mod3','quadratic'],cases=cases),indent=2)+'\n')
