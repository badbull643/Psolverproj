# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 0, 'hi': 6, 'd2': 5, 'pow': 2}
lo = param('lo')
hi = param('hi')
d2 = param('d2')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(tuples(integers(lo,hi),integers(lo,hi))),card(q),forall(u,q,forall(v,q,(u==v)|((u[0]-v[0])**pow+(u[1]-v[1])**pow>=d2))))
