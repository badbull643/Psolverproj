import json,random
from sympy import Matrix,symbols,expand,eye
x,y,z=symbols('x y z')
variables=(x,y,z)
cases={
 'sum':[x+2*y-z],
 'radius':[x*x+y*y+z*z],
 'cylinder':[x*x+y*y,z],
 'product':[x*y,z],
 'saddle':[x*y-z],
 'moments':[x+y+z,x*x+y*y+z*z],
 'symmetric':[x+y+z,x*y+x*z+y*z,x*y*z],
 'nested':[y-x**2,z-y**2],
 'curved':[y-x**3,z-x*y],
 'high':[y-x**4,z-x**5],
 'double':[x**2,y,z],
 'flat':[x**3,y,z],
 'constant':[0],
 'cubic':[x**3+y**3+z**3],
 'quartic':[x**4+y**4+z**4],
 'cross':[x*y,y*z],
 'mixed':[x**2+y**3,z],
 'shifted':[(x+1)**2+(y-2)**2,z],
 'recurrence':[x*y-z,(x*y-z)**2],
 'winding':[x*x-y*y,2*x*y,z],
}
rng=random.Random(3201)
rows=[]
for name,F in cases.items():
    rows.append([name,[str(expand(p)) for p in F],None])
    T=eye(3)
    for _ in range(6):
        a,b=rng.sample(range(3),2)
        T[a,:]+=rng.choice([-1,1])*T[b,:]
    sub=dict(zip(variables,T*Matrix(variables)))
    rows.append([name+'_mix',[str(expand(p).xreplace(sub).expand()) for p in F],T.tolist()])
json.dump(rows,open('inputs.json','w'),default=int)
