# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'n': 9240, 'zero': 0}
lo = param('lo')
n = param('n')
zero = param('zero')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,integers(lo,n),n%u==zero)
