# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': -120, 'hi': 120, 'a': 3, 'b': 3876, 'pow': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),q[0]**pow+a*q[1]**pow==b)
