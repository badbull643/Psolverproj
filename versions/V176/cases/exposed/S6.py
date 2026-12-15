# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 2, 'n': 25, 'cap': 9}
lo = param('lo')
hi = param('hi')
n = param('n')
cap = param('cap')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,functions(integers(1,n),integers(lo,hi)),forall(v,integers(lo,hi),count(i,integers(1,n),q[i]==v)<=cap))
