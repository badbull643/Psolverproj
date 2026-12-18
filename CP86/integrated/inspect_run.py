"""Independent evaluation of archived programs, contrasts and results."""
import sys,json
from collections import Counter
from campaign import Campaign,ARMS
from engine import Arena
from panel import datasets, scalar, status


def check(x):
    if not x:
        raise ValueError('invalid record')


def expression(t):
    if t.op=='arg':
        return 'x'+str(t.args[0].atom)
    if t.kind=='atom':
        return str(t.atom)
    return t.op+'('+','.join(map(expression,t.args))+')'


def verify_record(record):
    fit,dev,test=datasets()
    seen=set()
    excluded=[]
    for batch in (fit,dev,test):
        for row in batch[:]:
            k=(tuple(row[2]),tuple(row[3]))
            if k in seen:
                batch.remove(row)
                excluded.append(row[1])
            seen.add(k)
    check(excluded==record['excluded'])
    c=Campaign.load(record['state'])
    check(c.selected==record['selected'] and len(c.history)==len(fit))
    check(json.loads(json.dumps(c.save()))==record['state'])
    def receipt(r):
        t,_,_,_,cap,paid,_,_,p=r.args
        xs,ys=map(c.a.value,t.args)
        check(0<=paid.atom<=cap.atom==record['cap'])
        if p.kind=='atom' and p.atom is None:
            return False
        check(tuple(scalar(p,x) for x in xs)==ys)
        return True
    print('fit',sum(map(receipt,c.history)),len(fit),'work',sum(r.args[5].atom for r in c.history))
    print('acquired',len(c.library.args),'selected',c.selected,'excluded',excluded)
    for r in c.library.args:
        body,n,source=r.args
        check(all(any(t is z.args[0] for z in c.history) for t in source.args))
        print('rule',expression(body),n.atom,'ports',len(source.args),'sources')
    if c.reflection.op=='reflection':
        _,r,correct=c.reflection.args
        receipt(r)
        xs,ys=map(c.a.value,r.args[0].args)
        check(sum(scalar(c.method,x)==y for x,y in zip(xs,ys))==correct.atom)
        print('priority',expression(c.method),correct.atom,'of',len(xs),'work',r.args[5].atom)
    for key,batch in [('validation',dev),('exam',test)]:
        print(key,len(batch))
        print('arm ok wrong overflow misses work mixed reused requested resolved redirected')
        scores={}
        check(set(record[key])==set(ARMS))
        for arm in ARMS:
            rows=record[key][arm]
            check(len(rows)==len(batch))
            counts=Counter()
            for row,r in zip(batch,rows):
                check([r['family'],r['name']]==list(row[:2]))
                check(0<=r['work']<=record['cap'])
                p=Arena().unpack(r['program']) if r['program'] else None
                check(status(p,row)==r['status'])
                if r['witness']:
                    w=Arena().unpack(r['witness'])
                    if w.op=='contrast':
                        first,i,j,second=w.args
                        x,y=row[2][i.atom],row[2][j.atom]
                        check(row[3][i.atom]!=row[3][j.atom])
                        check(scalar(first,x)==scalar(first,y) and scalar(second,x)!=scalar(second,y))
                    else:
                        check(w.op=='collision')
                        i,j=w.args
                        check(row[2][i.atom]==row[2][j.atom] and row[3][i.atom]!=row[3][j.atom])
                counts.update(r['counts'])
                counts[r['status']]+=1
                counts['work']+=r['work']
            scores[arm]=(counts['ok'],-counts['work'])
            print(arm,*(counts[k] for k in 'ok wrong overflow miss work mixed_solution reused_solution requested resolved redirected'.split()))
        if key=='validation':
            check(max(ARMS,key=scores.get)==c.selected)
        else:
            print('family n',*ARMS)
            for family,n in Counter(x[0] for x in batch).items():
                print(family,n,*(sum(r['family']==family and r['status']=='ok' for r in record[key][arm]) for arm in ARMS))


if __name__=='__main__':
    with open(sys.argv[1]) as f:
        verify_record(json.load(f))
