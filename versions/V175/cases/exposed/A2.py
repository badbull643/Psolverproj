# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 80, 'a': -3, 'b': 137, 'c': 6, 'pow': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
c = param('c')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(u,integers(lo,hi),a*u**pow+b*u+c)
