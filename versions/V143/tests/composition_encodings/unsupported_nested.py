PARAMS={'N':5}
N=param('N');S,a,b=var('S'),var('a'),var('b')
PROBLEM=count(S,subsets(integers(1,N)),forall(a,integers(1,N),exists(b,S,b==a)))
