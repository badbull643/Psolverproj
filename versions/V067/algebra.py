"""Verify P2 rational identities. No search over solutions."""
from sympy import symbols, cancel
s,t=symbols('s t')
u=(s*s-1)/(2*s)
x=(1-u*t)/(1+t*t)
a=u+t*x
V=x*(1-s/t)
W=x*(s+1/t)
q=1/(2*s*t)
M=1-s*u*t*t
N=s*(1+t*t)-s*(s-u)*t
K=M+u*N
H=M*M+N*N
for label,expr in [
 ('A on circle',x*x+a*a-x-u*a),
 ('left half',1-2*x-(s+t)*(s*t-1)/(s*(1+t*t))),
 ('bisector',q*(1+s*s+2*s*(a-s*x))-x-s*a),
 ('unique intersection',a-s*x-(s*s+1)*(s*t-1)/(2*s*(1+t*t))),
 ('D',x*x*(1+s*s)-V*x-W*s*x),
 ('L',(s*x/t)**2+(s*x)**2+V*s*x/t-W*s*x),
 ('radical',(V-1)*M+(W-u)*N),
 ('K',K-(1+s*s)*(1-u*t)/2),
 ('polar',2*(M+s*N)*K-x*(1+s*s)*H-2*s*t*K*K),
 ('Q outside',q-x-(s*t-1)**2/(2*s*t*(1+t*t)))]:
    assert cancel(expr)==0,label
    print(label,'ok')
