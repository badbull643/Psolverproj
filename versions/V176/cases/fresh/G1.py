# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': -10, 'hi': 10, 'a': 2, 'b': 1, 'r2': 49, 'pow': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
r2 = param('r2')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),(q[0]-a)**pow+(q[1]+b)**pow<=r2)
