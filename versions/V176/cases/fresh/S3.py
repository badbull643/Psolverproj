# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 0, 'hi': 109, 'a': 2, 'b': 11}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),card(q),forall(u,q,forall(v,q,(u==v)|((abs(u-v)!=a)&(abs(u-v)!=b)))))
