# V116 exposed development control, M1-shaped but with a small cardinality.
# Human authored, not an independent test of discovery.
PARAMS = {'k': 3, 'lo': 1, 'zero': 0}
k,lo,zero = param('k'),param('lo'),param('zero')
n,S,a,b,c = [var(v) for v in ('n','S','a','b','c')]
PROBLEM = minimum(n, integers(lo,None), n,
    exists(S,subsets(integers(lo,None),k),
        member(n,S) & forall(a,S,forall(b,S,forall(c,S,(b*c)%a==0)))))
