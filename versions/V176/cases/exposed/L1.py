# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 1, 'n': 8, 'a': 0, 'b': 3, 'c': 5}
lo = param('lo')
hi = param('hi')
n = param('n')
a = param('a')
b = param('b')
c = param('c')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,sequences(integers(lo,hi),n),(q[a]==hi)&(q[b]==q[c]))
