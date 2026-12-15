# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 44, 'a': 1, 'b': 4, 'c': 9}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
c = param('c')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(integers(lo,hi)),card(q),forall(u,q,forall(v,q,(u==v)|((abs(u-v)!=a)&(abs(u-v)!=b)&(abs(u-v)!=c)))))
