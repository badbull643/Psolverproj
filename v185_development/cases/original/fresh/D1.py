# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 0, 'hi': 25, 't': 23, 'pow': 2}
lo = param('lo')
hi = param('hi')
t = param('t')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = minimum(q,tuples(integers(lo,hi),integers(lo,hi),integers(lo,hi)),q[0]**pow+q[1]**pow+q[2]**pow,q[0]+q[1]+q[2]==t)
