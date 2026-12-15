# Literal researcher/assistant transcription; no reference or derived hints.
PARAMS = {'lo': -10, 'hi': 10, 'a': 7, 'b': 6, 'pow5': 5, 'pow3': 3, 'zero': 0}
lo = param('lo')
hi = param('hi')
a = param('a')
b = param('b')
pow5 = param('pow5')
pow3 = param('pow3')
zero = param('zero')
u,v,w,q,i,j = [var(x) for x in ("u","v","w","q","i","j")]
PROBLEM = count(u,reals(lo,hi),u**pow5-a*u**pow3+b*u==zero)
