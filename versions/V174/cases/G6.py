# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 7, 'a': 1, 'b': 5, 'pow': 2}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
pow = param('pow')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = maximum(q,subsets(tuples(integers(lo,hi),integers(lo,hi))),card(q),forall(u,q,forall(v,q,(u==v)|(((u[0]-v[0])**pow+(u[1]-v[1])**pow!=a)&((u[0]-v[0])**pow+(u[1]-v[1])**pow!=b)))))
