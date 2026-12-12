def extra(n,k):return max(0,(n-k-2+2*k+2)//(2*k+3))
def exits(n,s):return max(0,(n-3*s-2+2*s)//(2*s+1))
def plan(n,k):
 s=extra(n,k);q=exits(n,s)
 def flags(side,skip,tail):
    for i in reversed(range(side,2*n,2)):
        if i!=skip:tail=(3*i+1,0,tail)
    return tail
 def A(start):
    p=0
    for i in reversed(range(start,2*n,2)):
        p=(3*i,p,(3*i+1,(3*i+2,0,1),0))
    return p
 seq=[];e=o=0
 for j in range(q+1):
    while o<e+s:
        seq.append((2*o+1,2*e));o+=1
    while e<min(o+s+1,n):
        seq.append((2*e,2*o+1));e+=1
 assert o<n and 0<=n-e<=s+1
 # Last even flags. After first zero, previous selectors must miss,
 # then check current selector or search the remaining suffix.
 p=A(2*o+1)
 for j in reversed(range(0,2*e,2)):p=(3*j+1,0,p)
 # already read suffix flags are one on this branch
 for i in range(2*(n-1),2*e-1,-2):
    a=(3*i,A(i+2),(3*i+2,0,1))
    for j in reversed(range(2*e,i,2)):a=(3*j,a,0)
    def then(t,h):
        if isinstance(t,int):return h if t else 0
        return (t[0],then(t[1],h),then(t[2],h))
    p=(3*i+1,then(a,flags(1,None,1)),p)
 for i,opp in reversed(seq):
    b=i%2
    p=(3*i,p,(3*i+1,(3*i+2,0,flags(1-b,None,1)),flags(b,i,A(opp))))
 return p
