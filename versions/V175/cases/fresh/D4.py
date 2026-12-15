# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 1, 'hi': 50, 'wm': 17, 'vm': 37, 'one': 1, 'pow': 2, 'cap': 140}
lo = param('lo')
hi = param('hi')
wm = param('wm')
vm = param('vm')
one = param('one')
pow = param('pow')
cap = param('cap')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),total(u,q,u**pow%vm+one),total(u,q,u%wm+one)<=cap)
