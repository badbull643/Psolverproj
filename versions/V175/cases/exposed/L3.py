# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 1, 'n': 18, 'a': 1, 'b': 2}
lo = param('lo')
hi = param('hi')
n = param('n')
a = param('a')
b = param('b')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,sequences(integers(lo,hi),n),forall(i,integers(0,n-b-1),q[i]+q[i+a]+q[i+b]==hi))
