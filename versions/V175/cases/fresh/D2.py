# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 0, 'hi': 55, 'm': 8, 'a': 1, 'z': 0}
lo = param('lo')
hi = param('hi')
m = param('m')
a = param('a')
z = param('z')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),card(q),forall(u,q,forall(v,q,(u==v)|(((u-v)%m!=z)&(abs(u-v)!=a)))))
