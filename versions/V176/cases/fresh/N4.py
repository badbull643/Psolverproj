# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 1, 'hi': 80000, 'm': 113, 'k': 17, 'z': 0}
lo = param('lo')
hi = param('hi')
m = param('m')
k = param('k')
z = param('z')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,tuples(integers(lo,hi),integers(lo,hi)),((q[0]+q[1])%m==z)&(q[0]*q[1]%k==z))
