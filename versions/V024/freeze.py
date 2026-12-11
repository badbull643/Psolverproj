import json, sympy as s
from pathlib import Path
x,y=s.symbols('x y')
h4=s.interpolate([(1,1),(2,6),(6,s.Rational(1,2)),(3,2)],x)
rows=[]; refs={}
def add(n,T,q=x,k=1,truth='true',reason='',witness=None,group='new maps'):
 rows.append(dict(id=n,T=[str(s.expand(t)) for t in T],q=str(q),lag=k,task='no_cycle' if k==0 else 'periodic_equality',group=group))
 refs[n]=dict(truth=truth,reason=reason,witness=witness)
for n,h,k,b in [('product',x,1,1),('negative_scale',x,-2,3),('zero_shift',x,1,0),('shifted_anchor',x+2,2,-3),('cubic',x**3+x,1,2),('decreasing',-x**3-2*x,1,0),('flat_derivative',x**3,1,1),('monotone_shift',x**3+2*x+4,3,5),('mixed_positive',x**3+x**2+x,1,2),('square',x**2,1,0),('interpolated_four_cycle',h4,1,0),('mixed_derivative',x**3-3*x,1,1)]:
 truth='false' if n=='interpolated_four_cycle' else ('unknown' if n in ('square','mixed_derivative') else 'true')
 add(n,(y,k*h*h.subs(x,y)+b),k=3,truth=truth,reason='V23 monotone product theorem' if truth=='true' else ('exact cycle' if truth=='false' else 'not classified independently'),witness=[[1,2],[2,6],[6,3],[3,1]] if truth=='false' else None,group='V23 family plus mixed-positive')
for n,F,truth,reason,w in [('nonseparable',x*y+x**2+y**2+1,'unknown','not classified independently',None),('nonsymmetric',x*y+x+1,'unknown','not classified independently',None),('linear_rotation',-x-y,'true','T^3 identity',None),('period_four',-x,'false','explicit four-cycle',[[1,0],[0,-1],[-1,0],[0,1]]),('constant',s.Integer(2),'true','only constant cycle',None),('shift',x+1,'true','no cycles as T^2 increments x',None),('square_second',y**2,'true','all y on a cycle nonnegative; square monotone on nonnegative domain; hence fixed',None)]:
 add(n,(y,F),k=3,truth=truth,reason=reason,witness=w,group='V23 family plus mixed-positive')
add('shear',(x+y,y),reason='T^n adds n*y to x')
add('nonlinear_shear',(x+y*y,y),reason='nonnegative drift y^2')
add('rotation',( -y,x),k=4,reason='T^4 identity')
add('rotation_wrong',(-y,x),truth='false',reason='explicit cycle',witness=[[1,0],[0,1],[-1,0],[0,-1]])
add('anisotropic',(2*x,y/2),reason='2^n x=x')
add('affine_drift',(x+y,y+1),k=0,reason='y increases by 1')
add('hidden_linear_drift',(x+y+1,-y),k=0,reason='x+y/2 increases by 1')
u=x-y*y; v=y+u*u
add('hidden_nonlinear_drift',(u+1+v*v,v),k=0,reason='x-y^2 increases by 1')
add('parabolic_drift',(x+1,y+2*x+1),q=y-x*x,reason='observable invariant')
add('square_map',(x*x,y),reason='x nonnegative on cycle and square monotone there')
add('positive_drift',(x+x*x,y),reason='x nondecreasing, equality on cycle')
add('flip_cubic',(x-2*x**3,y),truth='false',reason='explicit two-cycle',witness=[[1,0],[-1,0]])
add('swap_sum',(y,x),q=x+y,reason='observable invariant')
add('swap_wrong',(y,x),truth='false',reason='explicit two-cycle',witness=[[1,0],[0,1]])
add('contraction_energy',(x/2,y/2),q=x*x+y*y,reason='only origin periodic')
add('multiplicative_lag2',(x*y,y),k=2,reason='periodicity implies x=0 or y=±1')
add('multiplicative_wrong',(x*y,y),truth='false',reason='explicit two-cycle',witness=[[1,-1],[-1,-1]])
add('multiplicative_lag4',(x*y,y),k=4,reason='periodicity implies x=0 or y=±1')
add('cubic_increasing',(x**3+x,y),reason='strictly increasing scalar map has only fixed cycles')
add('decreasing_scalar',(-x**3,y),k=2,reason='decreasing scalar map has cycles of length at most two')
add('coupled_nonnegative',(x+x*x+y*y,y),reason='nonnegative drift')
add('conjugate_shear',(x+2*y+1,y+1),q=x-y*y,reason='observable invariant')
Path('protocol.json').write_text(json.dumps(dict(cases=rows,parameters=dict(potential_total_degree=4,anchor_degree=3,composition_total_degree_cap=60,composition_terms_cap=4000,repetitions=3,graph_states=3,graph_edges='six directed nonloop arcs, absent/good/bad; all 3^6',graph_partitions='all five partitions')),indent=2)+'\n')
Path('reference.json').write_text(json.dumps(refs,indent=2)+'\n')
print(len(rows))
