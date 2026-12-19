"""Follow-up: a collision in all available observations requests a generator edit."""
from self_edit import *

def split(groups,observations):
    for obs in observations:
        nxt=[]
        for g in groups:
            l=g&obs
            if not l or l==g:nxt.append(g)
            else:nxt.extend([l,g^l])
        groups=nxt
    return groups

def cost(groups,bad):
    return sum(min((g&bad).bit_count(),(g&~bad).bit_count()) for g in groups)

def run():
    a=Arena()
    c=load_c1(a)
    seed=start(a,c)
    tables=list(small())
    bad=requests(c,tables)[0]
    truth=packed(tables)
    masks={}
    data={}
    full=(1<<len(tables))-1
    def observe(g):
        if g not in data:
            eqs={canonical(a,x,y) for x,y in combinations(expand(a,g,2),2)}
            for eq in sorted(eqs,key=lambda t:repr(raw(t))):
                if eq not in masks:masks[eq]=truth(eq)
            groups=split([full],sorted(set(masks[e] for e in eqs)))
            mixed=[g for g in groups if g&bad and g&~bad]
            data[g]=(cost(groups,bad),eqs,mixed)
        return data[g]
    current=seed
    log=[]
    remaining=3
    while True:
        n,eqs,conflicts=observe(current)
        print('irreducible labelled errors',n,'mixed signatures',len(conflicts))
        row=dict(program=raw(current),minimum_errors=n,conflicting_signatures=len(conflicts))
        log.append(row)
        if not conflicts:break
        def index(m):return (m&-m).bit_length()-1
        focus=max(conflicts,key=lambda g:min((g&bad).bit_count(),(g&~bad).bit_count()))
        pair=[tables[index(focus&side)] for side in (~bad,bad)]
        # Persist the actual unsatisfied request as a B object.
        request=a.call('distinguish',current,*map(a.datum,pair))
        row.update(request=a.pack(request))
        if remaining==0:break
        queue=deque([(current,[])])
        seen={current}
        moves=[]
        best_depth=remaining
        while queue:
            g,path=queue.popleft()
            if len(path)>=best_depth:continue
            for act,m in edits(a,g):
                if m in seen:continue
                seen.add(m)
                v,more,_=observe(m)
                if not eqs<=more:continue  # Skip edits that lose available tests.
                if v<n:
                    best_depth=len(path)+1
                    moves.append((v,len(more),m,path+[act]))
                else:queue.append((m,path+[act]))
        row['tried']=len(seen)-1
        if not moves:break
        _,_,current,history=min(moves,key=lambda z:z[:2])
        remaining-=len(history)
        row['chosen']=history
    print('queries',len(data),'distinct laws',len(masks))
    save('requests_edit.json',log)
if __name__=='__main__':run()
