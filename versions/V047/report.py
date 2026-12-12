from collections import Counter
from itertools import zip_longest
Z=Counter()
for a,b in zip_longest(open('results.txt'),open('target.txt')):
 u=a.split();v=b.split();assert u[:2]==v[:2]
 if u[0].startswith('pair'):continue
 i,T,V,D,R,L,G,*_=map(int,u[1:])
 for j in range(4):
    ok,s,h=map(int,v[2+3*j:5+3*j])
    Z['ok',j]+=ok;Z['states',j]+=s;Z['transforms',j]+=h;Z['beyond',j]+=ok and T>G
    if j==3:assert ok==(D==T)
 if v[5]=='1' and v[8]=='0':Z['priceonly']+=1
 if v[5]=='0' and v[8]=='1':Z['degreeonly']+=1
print(Z)
