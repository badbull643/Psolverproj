# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': -100, 'hi': 100, 'p': 180}
lo = param('lo')
hi = param('hi')
p = param('p')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),q[0]*q[1]==p)
