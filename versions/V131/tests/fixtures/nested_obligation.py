# Exposed nested universal/conjunction control. Not a held-out problem.
PARAMS = {'k':3,'lo':1}
k,lo = param('k'),param('lo')
n,S,a,b = [var(v) for v in ('n','S','a','b')]
PROBLEM = minimum(n,integers(lo,None),n,
    exists(S,subsets(integers(lo,None),k),
        member(n,S) & forall(a,S,(a>=lo) & forall(b,S,(b*b)%a==0))))
