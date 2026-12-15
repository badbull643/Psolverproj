# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 100000, 'm': 127, 'k': 19, 'zero': 0}
lo = param('lo')
hi = param('hi')
m = param('m')
k = param('k')
zero = param('zero')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),((q[0]+q[1])%m==zero)&(q[0]*q[1]%k==zero))
