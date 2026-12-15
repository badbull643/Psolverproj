# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 2, 'n': 12, 't': 13, 'a': 1}
lo = param('lo')
hi = param('hi')
n = param('n')
t = param('t')
a = param('a')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,sequences(integers(lo,hi),n),forall(i,integers(0,n-a-1),q[i]!=q[i+a])&(total(i,integers(0,n-1),q[i])==t))
