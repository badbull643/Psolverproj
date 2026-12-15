# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 16, 'cap': 70}
lo = param('lo')
hi = param('hi')
cap = param('cap')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),card(q),total(u,q,u)<=cap)
