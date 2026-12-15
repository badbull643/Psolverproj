# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 9, 'k': 3}
lo = param('lo')
hi = param('hi')
k = param('k')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = minimum(u,integers(lo,hi),u,exists(q,functions(integers(lo,hi),integers(lo,u)),forall(v,integers(lo,u),count(i,integers(lo,hi),q[i]==v)<=k)))
