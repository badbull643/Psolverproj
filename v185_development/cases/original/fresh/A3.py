# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': -30, 'hi': 30, 'pow4': 4, 'pow2': 2, 'a': 14, 'b': 9}
lo = param('lo')
hi = param('hi')
pow4 = param('pow4')
pow2 = param('pow2')
a = param('a')
b = param('b')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = minimum(u,reals(lo,hi),u**pow4-a*u**pow2+b)
