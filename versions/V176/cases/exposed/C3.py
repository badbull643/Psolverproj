# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 1, 'n': 24}
lo = param('lo')
hi = param('hi')
n = param('n')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,sequences(integers(lo,hi),n),forall(i,integers(0,n-2),~((q[i]==hi)&(q[i+1]==hi))))
