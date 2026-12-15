# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 5, 'd2': 5, 'pow': 2}
lo = param('lo')
hi = param('hi')
d2 = param('d2')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(tuples(integers(lo,hi),integers(lo,hi)),tuples(integers(lo,hi),integers(lo,hi))),(q[0]!=q[1])&((q[0][0]-q[1][0])**pow+(q[0][1]-q[1][1])**pow==d2))
