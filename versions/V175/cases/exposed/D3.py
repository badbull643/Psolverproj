# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 22, 'cap': 75, 'm': 17, 'one': 1, 'pow': 2}
lo = param('lo')
hi = param('hi')
cap = param('cap')
m = param('m')
one = param('one')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),total(u,q,u**pow%m+one),total(u,q,u)<=cap)
