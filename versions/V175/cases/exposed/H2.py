# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 6, 'k': 3, 'a': 1}
lo = param('lo')
hi = param('hi')
k = param('k')
a = param('a')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,colourings(integers(lo,hi),k),forall(i,integers(lo,hi),forall(j,integers(lo,hi),~((abs(i-j)==a)|(abs(i-j)==hi-lo))|(q[i]!=q[j]))))
