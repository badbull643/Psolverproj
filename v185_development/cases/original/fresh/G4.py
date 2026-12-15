# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': -7, 'hi': 7, 'a': 2, 'b': 3, 'r2': 49, 'pow': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
r2 = param('r2')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,tuples(reals(lo,hi),reals(lo,hi)),a*q[0]+b*q[1],q[0]**pow+q[1]**pow<=r2)
