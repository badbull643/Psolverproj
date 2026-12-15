# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': -20, 'hi': 20, 'a': 10, 'b': 13, 'pow4': 4, 'pow2': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
pow4 = param('pow4')
pow2 = param('pow2')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = minimum(u,reals(lo,hi),u**pow4-a*u**pow2+b)
