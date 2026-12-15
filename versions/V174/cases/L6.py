# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': -10, 'hi': 10, 'r2': 9, 'pow': 2, 't': 5}
lo = param('lo')
hi = param('hi')
r2 = param('r2')
pow = param('pow')
t = param('t')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = forall(q,tuples(reals(lo,hi),reals(lo,hi)),(q[0]**pow+q[1]**pow>r2)|(q[0]+q[1]<=t))
