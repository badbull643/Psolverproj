# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 180, 'm': 7, 'r': 3}
lo = param('lo')
hi = param('hi')
m = param('m')
r = param('r')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,integers(lo,hi),u%m==r)
