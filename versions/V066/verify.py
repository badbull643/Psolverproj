"""Independent verifier. Only trusted pairs and the request, no hidden columns."""
class Check:
    def __init__(self):self.table={};self.cache={};self.work=0
    def insert(self,a,b):
        self.work+=2
        while a:
            key=a&-a;self.work+=2
            if key not in self.table:
                self.table[key]=a,b;self.work+=1;return
            u,w=self.table[key];a^=u;b^=w;self.work+=2
        assert b==0
    def forced(self,a):
        b=0;self.work+=1
        while a:
            j=a&-a
            assert j in self.table,'missing paid direction'
            u,v=self.table[j];a^=u;b^=v;self.work+=4
        return b
    def verify(self,x,y,T):
        piv={};V=[];self.work+=2
        while True:
            v=x;m=1<<len(V);self.work+=2
            while v:
                j=v&-v;self.work+=2
                if j not in piv:break
                u,w=piv[j];v^=u;m^=w;self.work+=2
            if not v:break
            V.append(x);piv[j]=(v,m);self.work+=2
            x=self.forced(x)
        value=0;self.work+=1
        if m not in self.cache:
            # No repeated squaring or solver code. Shift and cancel the monic relation.
            h=1
            for _ in range(T):
                h<<=1;self.work+=2
                if h>>len(V):h^=m;self.work+=1
            self.cache[m]=h;self.work+=1
        h=self.cache[m]
        for a in V:
            if h&1:value^=a;self.work+=1
            h>>=1;self.work+=2
        assert value==y
        return m
