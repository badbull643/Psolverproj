# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 240, 'm': 35, 'r': 6}
lo = param('lo')
hi = param('hi')
m = param('m')
r = param('r')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),q[0]*q[1]%m==r)
