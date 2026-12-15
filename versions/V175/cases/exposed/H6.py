# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 95, 'm': 9, 'd': 17, 'zero': 0}
lo = param('lo')
hi = param('hi')
m = param('m')
d = param('d')
zero = param('zero')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),card(q),forall(u,q,forall(v,q,(u==v)|(((u-v)%m!=zero)&(abs(u-v)!=d)))))
