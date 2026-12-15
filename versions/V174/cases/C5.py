# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 15, 'd': 3}
lo = param('lo')
hi = param('hi')
d = param('d')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,permutations(integers(lo,hi)),forall(i,integers(0,hi-lo-1),abs(q[i]-q[i+1])>=d))
