"""Independent bounded validation and transfer to live non-proof tasks."""
from itertools import product
from v148_experiment import *
from psolve import task_capabilities as K
from v147_experiment import library

def orders(n):
    if not n:yield ()
    else:
        for p in orders(n-1):
            for k in range(max(p,default=-1)+2):yield p+(k,)
def exhaustive(name,maxlen):
    fn=T.fast(N.named_query(name));count=0;nonempty=0
    for n in range(maxlen+1):
        for labels in orders(n):
            k=max(labels,default=-1)+1
            rows=tuple((2*i+1,x) for i,x in enumerate(labels))
            for statuses in product((None,False,True),repeat=k):
                facts=tuple((i,v) for i,v in enumerate(statuses) if v is not None)+((k+1,True),(k+2,False))
                for flag in (False,True):
                    target=[]
                    for row in rows:
                        if statuses[row[1]] is not flag:break
                        target.append(row)
                    # Reverse physical presentation; logical ordering by sparse positions.
                    result=fn({'_requests':rows[::-1],'_known':facts[::-1],'_flag':flag})
                    assert result==frozenset(target),(rows,facts,flag,result,target)
                    count+=1;nonempty+=bool(target)
    return dict(maxlen=maxlen,count=count,nonempty=nonempty)
def live(name,f):
    p=Q.Population(K.Capabilities(f,library()).handlers(),f['max_objects'],f['max_depth'],f['max_steps'])
    def obj(v,emit=False):return p.submit(Q.descriptor('term',T.wrap(v),options={'emit':emit}))
    ids=[obj(3),obj(5),obj(7),obj(11,True),obj(13,True),obj(17)]
    for i in (0,1,3,4,5):p.step(ids[i])
    assert [p.records[i].status for i in ids]==['done','done','pending','failed','failed','done']
    # Read status facts directly from the live population.
    facts=tuple((i,p.records[i].status=='done') for i in ids if p.records[i].status in ('done','failed'))
    traces=[]
    for flag,order in ((True,(0,1,2,3,4,5)),(False,(3,4,2,0,1,5))):
        rows=tuple((2*j+1,ids[i]) for j,i in enumerate(order))
        d=Q.descriptor('term',N.named_query(name),env={'_requests':rows,'_known':facts,'_flag':flag})
        t=p.submit(d);p.step(t);result=p.records[t].public;assert result==frozenset(rows[:2])
        traces.append(dict(flag=flag,query=t,selected=R.encode(result),rows=R.encode(rows)))
        if flag:
            deps=tuple(i for _,i in sorted(result))
            consumer=p.submit(Q.descriptor('term',T.param('v0')+T.param('v1'),options={'input_names':('v0','v1')},deps=deps));p.step(consumer)
            assert p.records[consumer].public==8
    return dict(ids=ids,facts=R.encode(facts),queries=traces,consumer=consumer,consumer_value=p.records[consumer].public,events=p.events,work=p.work)
def main():
    f=frozen();name=frozen_name();start=time.process_time_ns()
    out=dict(exhaustive=exhaustive(name,f['order_diagnostic_max']),live=live(name,f))
    out['cpu_ns']=time.process_time_ns()-start
    print(out['exhaustive'],'live consumer',out['live']['consumer_value'],'events',len(out['live']['events']))
    path=ROOT/'diagnostics.json'
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(path)));print('diagnostics exact replay')
    else:save(path,out)
if __name__=='__main__':main()
