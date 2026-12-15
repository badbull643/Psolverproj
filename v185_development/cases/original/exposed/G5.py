# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': -5, 'hi': 5, 'r2': 25, 'pow': 2}
lo = param('lo')
hi = param('hi')
r2 = param('r2')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,tuples(reals(lo,hi),reals(lo,hi)),q[0]+q[1],q[0]**pow+q[1]**pow<=r2)
