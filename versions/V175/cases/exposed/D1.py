# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 12, 'cap': 30}
lo = param('lo')
hi = param('hi')
cap = param('cap')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),total(u,q,u),total(u,q,u)<=cap)
