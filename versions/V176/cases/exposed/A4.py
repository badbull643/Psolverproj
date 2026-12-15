# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': -100, 'hi': 100, 'a': 2, 'b': 31, 'pow': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = minimum(q,tuples(integers(lo,hi),integers(lo,hi)),(q[0]-q[1])**pow+(q[0]+a*q[1]-b)**pow)
