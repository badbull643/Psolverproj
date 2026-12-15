# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': -40, 'hi': 40, 'a': -9, 'b': 22, 'pow': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,integers(lo,hi),u**pow+a*u==b)
