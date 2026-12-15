# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': 1, 'hi': 50000000, 'm': 77, 'r': 4, 'power': 2}
lo = param('lo')
hi = param('hi')
m = param('m')
r = param('r')
power = param('power')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,integers(lo,hi),u**power%m==r)
