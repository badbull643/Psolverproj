PARAMS={'N':5}
N=param('N'); S,a,b=var('S'),var('a'),var('b')
PROBLEM=maximum(S,subsets(integers(1,N)),card(S),forall(a,S,forall(b,S,~((a==1)|((a<b)&(b-a==2))))))
