# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 1, 'hi': 60}
lo = param('lo')
hi = param('hi')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),card(q),forall(u,q,forall(v,q,forall(w,q,(u==v)|(u==w)|(v==w)|(u+v!=w)))))
