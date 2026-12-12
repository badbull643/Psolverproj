from random import Random
def node(op,x,y):return (op,x,y)
def add(x,y):return node('+',x,y)
def mul(x,y):return node('*',x,y)
def sub(x,y):return node('-',x,y)
def generate():
    for family in ['example','chain','linear','congruence','affine','repeat','cancel','alias','wide','false']:
        for t in range(1 if family=='example' else 6):
            rng=Random(70000+100*t+len(family))
            a,x,y,z,w,v=rng.sample(range(6),6)
            b=mul(a,x);c=mul(b,y);h=mul(c,z)
            O=list(range(6));L=a
            if family=='example':R=c;O=[x,y]
            if family=='chain':R=mul(h,w);O+=[b,c]
            if family=='linear':R=sub(mul(b,z),mul(mul(a,y),w));O+=[b,mul(a,y)]
            if family=='congruence':
                # b=v+ax, c=w+ay. Find k in bc-vw = ak.
                b=add(v,b);c=add(w,mul(a,y));R=sub(mul(b,c),mul(v,w));O+=[b,c]
            if family=='affine':
                # f(s)=z*(x*s+y)+w
                f=lambda s:add(mul(z,add(mul(x,s),y)),w)
                L=sub(a,v);R=sub(f(a),f(v));O+=[f(a),f(v)]
            if family=='repeat':R=mul(sub(b,mul(a,y)),sub(x,y));O+=[b,mul(a,y)]
            if family=='cancel':R=sub(add(mul(b,y),mul(a,z)),mul(a,z));O+=[b,mul(a,z)]
            if family=='alias':R=mul(add(b,mul(a,y)),sub(z,w));O+=[add(x,y),sub(z,w)]
            if family=='wide':R=mul(mul(h,w),v)
            if family=='false':
                # x|b and x|c gives no reason for b|c
                L=b;R=mul(x,y);O+=[L,R]
            rng.shuffle(O)
            yield family,t,(L,R,O)
