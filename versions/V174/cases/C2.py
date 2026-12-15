# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 12, 'k': 4, 't': 27}
lo = param('lo')
hi = param('hi')
k = param('k')
t = param('t')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,subsets(integers(lo,hi),k),total(u,q,u)==t)
