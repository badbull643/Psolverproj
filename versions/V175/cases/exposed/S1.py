# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 1, 'n': 8, 'k': 4}
lo = param('lo')
hi = param('hi')
n = param('n')
k = param('k')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,functions(integers(1,n),integers(lo,hi)),count(i,integers(1,n),q[i]==hi)==k)
