import functools,collections
C=collections.Counter()
def canonical(cs):return tuple(sorted(set(tuple(sorted(c)) for c in cs)))
@functools.lru_cache(None)
def solve(cs):
    C['distinct_queries']+=1
    clauses=tuple((sum(1<<(x-1) for x in set(c) if x>0),sum(1<<(-x-1) for x in set(c) if x<0)) for c in cs)
    def go(p,n):
        C['reference_nodes']+=1
        while True:
            units=[];best=None;changed=False
            for a,b in clauses:
                if a&p or b&n:continue
                aa=a&~n;bb=b&~p;u=aa|bb
                if not u:return False
                if u&(u-1)==0 and not (aa and bb):units.append((aa,bb))
                if best is None or u.bit_count()<best.bit_count():best=u
            if best is None:return True
            for a,b in units:
                if a&n or b&p:return False
                if a&~p or b&~n:changed=True
                p|=a;n|=b
            if not changed:break
        bit=best&-best
        return go(p|bit,n) or go(p,n|bit)
    return go(0,0)
def is_sat(cs):C['queries']+=1;return solve(canonical(cs))
def check_model(cs,model):
    m={int(k):v for k,v in model.items()};assert all(any(m[abs(l)]==(l>0) for l in c) for c in cs)
