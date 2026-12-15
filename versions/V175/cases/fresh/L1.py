# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 0, 'hi': 1, 'n': 9, 'a': 0, 'b': 1, 'c': 2, 'd': 5, 't': 2}
lo = param('lo')
hi = param('hi')
n = param('n')
a = param('a')
b = param('b')
c = param('c')
d = param('d')
t = param('t')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = exists(q,sequences(integers(lo,hi),n),(q[a]+q[b]+q[c]==t)&(q[c]==q[d]))
