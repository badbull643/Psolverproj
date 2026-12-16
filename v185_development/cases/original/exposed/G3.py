# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 500, 'a': 2, 'b': 401, 'c': 3, 'd': 619}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
c = param('c')
d = param('d')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),(q[0]+a*q[1]<=b)&(c*q[0]+q[1]<=d))
