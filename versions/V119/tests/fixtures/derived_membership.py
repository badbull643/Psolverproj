# Exposed control: the membership needed for the bound is itself a conclusion.
PARAMS = {'k':3,'lo':1}
k,lo = param('k'),param('lo')
n,S,a,b,c = [var(v) for v in ('n','S','a','b','c')]
PROBLEM = minimum(n,integers(lo,None),n,
    exists(S,subsets(integers(lo,None),k),
        forall(a,S,member(n,S)) & forall(b,S,forall(c,S,(c*c)%b==0))))
