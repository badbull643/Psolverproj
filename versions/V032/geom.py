import sympy as s
m,h=s.symbols('m h')
d=m*m+h*h
u=h*(h-1)*m/d
v=1+(h-1)*m*m/d
# Q=A+t(h,m)
U=(u-2*m)/2
V=(v+2*h-1)/2
# radical axis of Gamma and HQ circle through Q has coefficients u-2m,v+2h-1
t=s.factor(-2*((u-m)*V-(v+(h-1)/2)*U)/(U*U+V*V))
x=s.factor(u+t*V)
y=s.factor(v-t*U)
print('y',y)
w=s.factor((x*x+y*y-m*x)/y)
print(s.factor((x-m/2)*(y-(h+v)/2)-(y-w/2)*(x-u/2)))
