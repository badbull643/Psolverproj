# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': -50, 'hi': 50, 'pow': 2, 'a': 7, 'b': 18}
lo = param('lo')
hi = param('hi')
pow = param('pow')
a = param('a')
b = param('b')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,integers(lo,hi),u**pow+a*u==b)
