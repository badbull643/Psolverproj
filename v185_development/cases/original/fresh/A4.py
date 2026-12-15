# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': -10, 'hi': 10, 'pow6': 6, 'pow4': 4, 'pow2': 2, 'a': 13, 'b': 36, 'z': 0}
lo = param('lo')
hi = param('hi')
pow6 = param('pow6')
pow4 = param('pow4')
pow2 = param('pow2')
a = param('a')
b = param('b')
z = param('z')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,reals(lo,hi),u**pow6-a*u**pow4+b*u**pow2==z)
