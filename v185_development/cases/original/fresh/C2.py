# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 1, 'hi': 36, 't': 31}
lo = param('lo')
hi = param('hi')
t = param('t')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),card(q),forall(u,q,forall(v,q,(u==v)|(u+v!=t))))
