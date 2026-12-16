# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 1, 'hi': 75000000, 'pow': 3, 'm': 91, 'r': 1}
lo = param('lo')
hi = param('hi')
pow = param('pow')
m = param('m')
r = param('r')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,integers(lo,hi),u**pow%m==r)
