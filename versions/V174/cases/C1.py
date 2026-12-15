# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 1, 'n': 10, 'k': 4}
lo = param('lo')
hi = param('hi')
n = param('n')
k = param('k')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,sequences(integers(lo,hi),n),count(i,integers(0,n-1),q[i]==hi)==k)
