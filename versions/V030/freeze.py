import json
from sympy import symbols,expand,Matrix
x,y,z=symbols('x y z')
inputs=[]
def add(name,u,v,slack=3,B=None):
    if B is None:
        B=[[1,1],[1,-2],[-2,1]]
    f=list(Matrix(B)*Matrix([u,v]))
    f[-1]-=slack
    inputs.append([name,B,[str(expand(g)) for g in f]])

seeds=[x, x+2*y-z,x*y-z,x*x+y*y+z*z,x*y+y*z+z*x,
       x*y*z+x-y,(x-y)**2*(y-z)+z,x**4+x*y*z-y*y,
       (x*y-z)**2+x+y,x**5+y]
for i,h in enumerate(seeds):
    add('A'+str(i),h**2+2*h+3,h**3-h+1)
    add('B'+str(i),2*h**2-1,h**4+h**2,0,[[2,-1],[-1,2],[-3,0]])
add('constant',2,-1)
add('planes',x,y)
add('area_length',x*y-z,x*x+y*y)
add('symmetric',x+y+z,x*y+y*z+z*x)
add('shared_factor',x*y,x*z)
add('one_output',(x-y)**2,7)
add('no_witness',x,y,-1)
add('variable_slack',x*y,z,x*x+1)
add('free',x*y,z,0,[[1,0],[0,1]])
add('partial',x*y,z,0,[[1,0],[-1,0],[0,1]])
json.dump(inputs,open('inputs.json','w'),indent=2)
