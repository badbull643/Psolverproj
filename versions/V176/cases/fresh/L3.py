# Literal V175 transcription; no derived hints or references.
PARAMS = {'lo': 0, 'hi': 1, 'n': 42, 'a': 1, 'b': 4}
lo = param('lo')
hi = param('hi')
n = param('n')
a = param('a')
b = param('b')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(q,sequences(integers(lo,hi),n),forall(i,integers(0,n-1),forall(j,integers(0,n-1),~((abs(i-j)==a)|(abs(i-j)==b))|~((q[i]==hi)&(q[j]==hi)))))
