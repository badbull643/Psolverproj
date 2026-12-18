"""Post hoc objective-overlap and archive checks."""
from reuse_test import *
def main():
    a=Arena()
    tree=read('reuse_model.json')
    evidence=a.unpack(tree['evidence'])
    prior=a.unpack(read('reuse_history.json'))
    counts=Counter()
    for event in prior.args:
        report,win=event.args
        x,y=report.args[:2]
        insist(compare(a,x,y) is report)
        for receipt in (x,y):
            if receipt.args[2].atom:counts[receipt.args[-1]]+=1
        insist(bool(win.atom)==((y.args[2].atom,-y.args[3].atom)>(x.args[2].atom,-x.args[3].atom)))
    insist([counts[t] for t in evidence.args]==tree['frequencies'])
    # Drop both stored equations structurally matching the two known algebraic
    # laws (left translations commute, and associativity). Remove globally.
    x,y,z='p0','p1','p2'
    def F(u,v):return ['F',u,v]
    def eq(l,r):return make(a,['A',x,['A',y,['A',z,['=',l,r]]]])
    blocked={eq(F(x,F(y,z)),F(y,F(x,z))),eq(F(x,F(y,z)),F(F(x,y),z))}
    insist(blocked<=set(evidence.args))
    ablated={**tree,'evidence':a.pack(a.seq(*(t for t in evidence.args if t not in blocked)))}
    result={}
    for name in ['use_test.json','reuse_extra.json']:
        data=read(name)
        run=[]
        for i,item in enumerate(data['tasks']):
            pair=item[-1]
            obs=Observation(a,pair)
            for arm in data['arms'].values():
                row=arm['rows'][i]
                if row['solved']:
                    t=make(a,row['law'])
                    vals=[interpret(t,f) for f in pair]
                    insist(vals[0]!=vals[1])
                    insist(vals==[truth(t,f,Counter()) for f in pair])
            # The original query indices are only used to address tables.
            run.append((a.call('distinguish',start(a,load_c1(a)),a.atom(0),a.atom(1)),pair))
        totals,rs=trial(a,run,ablated,'library')
        totals.pop('time')
        print(name,totals)
        result[name]=dict(totals=dict(totals),rows=rs)
    save('reuse_audit.json',result)
if __name__=='__main__':main()
