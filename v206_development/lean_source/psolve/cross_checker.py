from . import base_engine as B,base_objects as O,recursive_checker as C,semantic as S
Invalid=B.Invalid
class Checker(C.Checker):
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;m=self.m;t0,b=O.need(w,'proof',2)
        if t is not t0:raise Invalid('foreign task')
        op=b.op
        if op=='proof/semantic-root':
            child,=O.need(b,op,1);out=self.check(S.root(a,t),child)
            if type(a.value(out)) not in (bool,int,S.F):raise Invalid('not exact scalar root')
        elif op=='proof/semantic-leaf':
            if b.args:raise Invalid('leaf payload')
            x,e=O.need(t,'task/semantic',2);out=a.datum(S.scalar(a,x,a.value(e),m))
        elif op=='proof/semantic-step':
            p,q=O.need(b,op,2)
            def children(tasks,proofs):
                if proofs.kind!='tuple' or len(tasks.args)!=len(proofs.args):raise Invalid('incomplete child cover')
                return a.seq(*(self.check(k,v) for k,v in zip(tasks.args,proofs.args)))
            f=children(S.prepare(a,t),p)
            s=children(S.complete(a,t,f,m),q)
            out=a.datum(S.finish(a,t,f,s,m))
        else:return super().check(t,w)
        m.pay('semantic_check');self.cache[w]=(t,out);return out
