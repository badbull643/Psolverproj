"""Retrospective controls. Same libraries of questions, greedy GBS vs backtracking."""
from opt import *
def run(rows,n):
    T=[];U=(1<<n)-1
    def node(V):
        k=V.bit_count()
        if k==1:return -V.bit_length()
        _,_,j=min((abs(k-2*(V&m).bit_count()),len(g),j) for j,(m,g) in enumerate(rows))
        m,g=rows[j];idx=len(T);T.append(None)
        assert 0<V&m<V
        T[idx]=g,node(V&m),node(V&~m)
        return idx
    node(U)
    return T
if __name__=='__main__':
    q=load('main.json');L=list(map(lambda g:tuple(map(tuple,g)),q['reps']))
    T={};t=now()
    f=load('five.json');r=Random(560501)
    more=[random_graph(r,6) for _ in range(5000)]
    six=f+[(truth(L,g),g) for g in more if len(g)==6]
    T['prepare']=now()-t
    for name,rows in [('five',f),('six',six)]:
        t=now();tree=run(rows,len(L));T[name]=now()-t
        s=assess(tree,L);print(name,s)
        save('greedy_'+name+'.json',tree)
    save('strong_ns.json',T)
