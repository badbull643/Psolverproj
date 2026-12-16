# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 400, 'm': 11, 'r': 4, 'k': 17, 't': 9}
lo = param('lo')
hi = param('hi')
m = param('m')
r = param('r')
k = param('k')
t = param('t')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = minimum(u,integers(lo,hi),u,(u%m==r)&(u%k==t))
