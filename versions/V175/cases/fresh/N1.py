# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 1, 'hi': 193, 'm': 7, 'k': 11, 'z': 0}
lo = param('lo')
hi = param('hi')
m = param('m')
k = param('k')
z = param('z')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,integers(lo,hi),(u%m==z)|(u%k==z))
