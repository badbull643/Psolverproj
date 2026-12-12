from cases import *
from proof import val
def more():
    for i in range(24):
        r=Random(700991+i)
        a,x,y,z,w,v=r.sample(range(6),6);O=list(range(6))
        sq=lambda s:mul(s,s)
        if i%6==0:q=mul(sq(x),mul(x,y))
        if i%6==1:q=sub(sq(x),mul(y,z))
        if i%6==2:q=mul(sq(x),sq(y));O+=[sq(x),sq(y)]
        if i%6==3:q=sub(add(mul(x,y),sq(z)),sq(z))
        if i%6==4:
            x,y,z=0,1,2;a=5
            # 2+3-5=0 at the anchor
            q=sq(sub(add(x,y),z))
        if i%6==5:q=mul(sub(x,y),add(x,y))
        r.shuffle(O)
        yield 'extra'+str(i%6),i,(a,mul(a,q),O)
def get_limits(L,R,O,C):
    def upper(o,i):
        if type(o)==int:return int(o==i)
        op,x,y=o;d=upper(x,i);e=upper(y,i)
        return d+e if op=='*' else max(d,e)
    D=[];fixed=[2,3,5,7,11,13]
    for i in range(6):
        z=[]
        for h in range(5):
            v=fixed[:];v[i]+=h
            l=val(L,v);r=val(R,v);C['line_probes']+=1
            if not l or r%l:break
            z.append(r//l)
        d=0
        for k in range(1,len(z)):
            z=[b-a for a,b in zip(z,z[1:])]
            if z[0]:d=k
        if d:D.append((i,d,[upper(o,i) for o in O]))
    return D
