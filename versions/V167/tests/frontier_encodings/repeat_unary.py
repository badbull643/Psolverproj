PARAMS={"N":10}
N=param("N"); S,a,b=var("S"),var("a"),var("b")
PROBLEM=maximum(S,subsets(integers(1,N)),card(S),forall(a,S,forall(b,S,~((a==b)&(a%3==0)))))
