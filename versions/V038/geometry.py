from sympy import symbols,Matrix,factor
x,y,z=symbols('x y z',positive=True)
a,b,c=y+z,x+z,x+y
u,v,w=x*y*c,y*z*a,x*z*b
A=(u+w-v)/(2*x);B=(u+v-w)/(2*y);C=(v+w-u)/(2*z)
G=Matrix([[c*c,(c*c+b*b-a*a)/2],[(c*c+b*b-a*a)/2,b*b]])
L=Matrix([A-B,A-C]);D=Matrix([c*c,b*b])
f=factor((L.T*G.adjugate()*L)[0]-(D.T*G.adjugate()*D)[0])
print(f)
print(factor(f/((b*b+c*c-a*a)*(a*a+c*c-b*b)*(a*a+b*b-c*c))))
