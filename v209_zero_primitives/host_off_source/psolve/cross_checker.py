from . import base_engine as B,base_objects as O,recursive_checker as C,semantic as S,compact as Q,symbolic as Z,symbolic_fibre as F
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
        elif op=='proof/symbolic-root':
            child,=O.need(b,op,1);out=self.check(Z.statistic_task(a,t,m),child)
        elif op=='proof/symbolic-statistic':
            order,=O.need(b,op,1);out=a.datum(Z.statistic(a,t,order,m))
        elif op=='proof/compact-symbolic-fibre':
            witness,=O.need(b,op,1);out=a.datum(F.fibre(a,t,witness,m))
        elif op=='proof/compact-product':
            ps,=O.need(b,op,1);ts=Q.partition(a,t,m)
            if ps.kind!='tuple' or len(ps.args)!=len(ts.args):raise Invalid('incomplete component cover')
            vals=a.seq(*(self.check(k,v) for k,v in zip(ts.args,ps.args)))
            out=a.datum(Q.finish(a,t,vals,m))
        elif op=='proof/compact-fibre':
            if b.args:raise Invalid('fibre payload')
            out=a.datum(Q.fibre(a,t,m))
        elif op=='proof/compact-table':
            if b.args:raise Invalid('table payload')
            out=Q.table(a,t,m)
        elif op=='proof/compact-network':
            ps,q=O.need(b,op,2);ts=Q.table_tasks(a,t,m)
            if ps.kind!='tuple' or len(ps.args)!=len(ts.args):raise Invalid('incomplete factor cover')
            vals=a.seq(*(self.check(k,v) for k,v in zip(ts.args,ps.args)))
            out=self.check(Q.contract_task(a,t,vals,m),q)
        elif op=='proof/compact-contract':
            order,=O.need(b,op,1);out=a.datum(Q.contraction(a,t,order,m))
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
