# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': -10, 'hi': 10, 'r2': 16, 'pow': 2, 't': 5}
lo = param('lo')
hi = param('hi')
r2 = param('r2')
pow = param('pow')
t = param('t')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = forall(q,tuples(reals(lo,hi),reals(lo,hi)),(q[0]**pow+q[1]**pow>r2)|(q[0]+q[1]<=t))
