# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 0, 'hi': 1, 'n': 38, 'a': 1, 'b': 3}
lo = param('lo')
hi = param('hi')
n = param('n')
a = param('a')
b = param('b')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,sequences(integers(lo,hi),n),forall(i,integers(0,n-1),forall(j,integers(0,n-1),~((abs(i-j)==a)|(abs(i-j)==b))|~((q[i]==hi)&(q[j]==hi)))))
