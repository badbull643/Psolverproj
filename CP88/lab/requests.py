"""Post hoc extension. Construct actual subgoals and lift each proof."""
import random,json
from lab import Arena,make,raw,gaps,search,audit,sites,put,match
from study import panel,cases


def solve(case,fallback):
    a=Arena()
    source=make(a,case['start'])
    goal=make(a,case['goal'])
    steps=[]
    work=attempts=0
    log=[]
    finished=False
    # Split only ground residuals. A witness across holes needs a joint search.
    for path,x,y in gaps(source,goal):
        if not path or work>=64 or any(z.kind=='atom' and z.atom.startswith('?') for _,z in sites(goal)):
            break
        request={'start':raw(x),'goal':raw(y),'rules':case['rules']}
        result=search(request,'guided',64-work)
        work+=result['expansions']
        attempts+=result['attempts']
        log.append([list(path),raw(x),raw(y),result['expansions'],result['steps'] is not None])
        if result['steps'] is None:
            break
        audit(request,result)
        for j,d,sub,v in result['steps']:
            source=put(a,source,path,make(a,v))
            steps.append([j,d,list(path)+sub,raw(source)])
    env={}
    whole=False
    if match(goal,source,env):
        finished=True
    elif fallback and work<64:
        whole=True
        # Reopen the original root, even if one speculative branch succeeded.
        result=search(case,'guided',64-work)
        work+=result['expansions']
        attempts+=result['attempts']
        if result['steps'] is not None:
            steps=result['steps']
            env={k:make(a,v) for k,v in result['witness'].items()}
            finished=True
    out=dict(steps=steps if finished else None, witness={k:raw(v) for k,v in env.items()},
             expansions=work,attempts=attempts,requests=log,root=whole)
    if finished:
        audit(case,out)
    return out


def coupled():
    rng=random.Random(86193)
    for i in range(40):
        n=rng.choice([3,4,5])
        x=['F',*('a'+str(j) for j in range(n))]
        y=['F',*('b'+str(j) for j in range(n))]
        # Only the surrounding context has a bridge. One child need not match.
        rules=[[x,'k'],['k',y]]
        missing=rng.randrange(n)
        for j in range(n):
            if j!=missing:
                rules.append([x[j+1],y[j+1]])
            rules.append([x[j+1],'d'+str(j)])
        rng.shuffle(rules)
        yield 'coupled',dict(start=x,goal=y,rules=rules)


if __name__=='__main__':
    for name,case in [*cases(),*panel(),*coupled()]:
        ref=search(case,'guided',64)
        if ref['steps'] is not None:
            audit(case,ref)
        print(json.dumps([name,case,dict(guided=ref,split=solve(case,False),reopen=solve(case,True))],separators=(',',':')))
