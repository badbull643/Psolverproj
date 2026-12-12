from variation import *
import variation
# Same solver. Replace cut for the two multidegree controls. Replace get_limits.
from pathlib import Path
import inspect
def exact(L,R,O,C):
    def deg(e):
        p=poly(e);C['terms']+=len(p)
        return [max((a[i] for a in p),default=0) for i in range(6)]
    p,q=deg(L),deg(R);B=list(map(deg,O))
    return [(i,(y-x if full else 1),[z[i] for z in B]) for i,(x,y) in enumerate(zip(p,q)) if y>x]
src=inspect.getsource(variation.solve)
assert src.count('skip=cut(bag)')==1
exec(src.replace('skip=cut(bag)','skip=False').replace('D=get_limits(','D=exact('))
if __name__=='__main__':
    o={};times={};tasks=list(generate())+list(more())
    for i,(f,t,task) in enumerate(tasks):
        k=f+'_'+str(t);o[k]={};times[k]={}
        for full in [i%2,1-i%2]:
            arm='exact' if full else 'support'
            z=ns();r,ts=solve(task,'need_root_inv');times[k][arm]=[ns()-z]+ts
            o[k][arm]=r
    for arm in ['support','exact']:
        for gr in ['primary','more']:
            G=[k for k in o if k.startswith('extra')==(gr=='more')]
            print(arm,gr,len(G),sum(o[k][arm]['expr'] is not None for k in G),sum(o[k][arm]['work'].get('tries',0) for k in G),sum(times[k][arm][0] for k in G)/1e6)
    for name,d in [('control',o),('control_time',times)]:Path(name+'.json').write_text(json.dumps(d,sort_keys=True)+'\n')
