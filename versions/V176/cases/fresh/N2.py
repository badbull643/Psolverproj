# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 1, 'hi': 210, 'm': 41, 'r': 8}
lo = param('lo')
hi = param('hi')
m = param('m')
r = param('r')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),q[0]*q[1]%m==r)
