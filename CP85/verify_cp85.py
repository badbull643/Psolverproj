"""Evaluate the exported B models via an independent bottom-up stack VM."""
from collections import Counter
import json,operator
from cp85_experiment import TRAIN,EXAM,prefix,OUT,Research,restore,CAP,SEEDS

BINARY={'+':operator.add,'-':operator.sub,'*':operator.mul,'%':operator.mod,
        '//':operator.floordiv,'==':operator.eq,'<':operator.lt}


def check(ok):
    if not ok: raise ValueError('evidence mismatch')


def compile_code(p):
    op,*args=p
    if op in ('a','n','j','int'): return [p]
    if op=='loop': return compile_code(args[0])+[('repeat',compile_code(args[1]))]
    if op=='read': return compile_code(args[1])+[('get',args[0])]
    return compile_code(args[0])+compile_code(args[1])+[(op,)]


def calc(code,seq,parents,j=0,acc=0):
    stack=[]
    for instruction in code:
        op,*args=instruction
        if op=='repeat':
            v=stack.pop()
            for i in range(len(seq)+1):
                v=calc(args[0],seq,parents,i,v)
                if v.bit_length()>4096: raise OverflowError
        elif op=='get':
            k=stack.pop()
            source=seq if args[0]==-1 else parents[args[0]]
            v=source[k] if k in range(len(source)) else 0
        elif op=='int': v=args[0]
        elif op=='j': v=j
        elif op=='n': v=len(seq)
        elif op=='a': v=acc
        else:
            y,x=stack.pop(),stack.pop()
            v=int(BINARY[op](x,y))
        stack.append(v)
    check(len(stack)==1)
    return stack[0]


def forecast(model,parents,n=41):
    seed,p=model
    check(len(seed)==3)
    seq=list(seed)
    code=compile_code(p)
    while len(seq)<n:
        v=calc(code,seq,parents)
        if v.bit_length()>4096: raise OverflowError
        seq.append(v)
    return tuple(seq)


def status(model,parents,task):
    if model is None: return 'miss'
    check(forecast(model,parents,12)==prefix(task))
    try:
        return 'ok' if forecast(model,parents)==prefix(task,41) else 'wrong'
    except (OverflowError,ZeroDivisionError): return 'undefined'


def read(name):
    return json.loads((OUT/(str(name)+'.json')).read_text())


def audit_exam(w,parents,cap,counts):
    rows=restore(w)
    check(len(rows)==len(EXAM))
    for (name,st,c,m,j),t in zip(rows,EXAM):
        check(name==t[1] and 0<=c<=cap and bool(m)==bool(j))
        check(status(m,parents,t)==st)
        counts['exam attempts']+=1
    return sum(r[1]=='ok' for r in rows)


def audit(seed,record,counts):
    w=read(seed)
    s=Research.load(w)
    check(w==s.save())
    parents=[]
    tasks={prefix(t):t for t in TRAIN}
    check(len(tasks)==len(TRAIN))
    observed={}
    for data,attempt,v,goal,work,job in s.events:
        check(v==len(parents) and data in tasks and data not in observed)
        check(0<work<=90000)
        counts['searches']+=1
        if job:
            model=s.bank[v]
            st=status(model,parents,tasks[data])
            observed[data]=st
            parents.append(forecast(model,parents))
    check(len(parents)==len(s.bank))
    check(set(tasks)==set(observed)|{z[0] for z in s.pending})
    for v,job,old,new,keep,candidate in s.changes:
        check(not keep or new<old)
        counts['mutations']+=1
        counts['accepted']+=keep
    hist=[audit_exam(rows,parents[:int(k)],CAP,counts) for k,rows in record['marks'].items()]
    scores={k:audit_exam(rows,parents,4*CAP if k=='learned4' else CAP,counts)
            for k,rows in record['tests'].items()}
    print(seed,Counter(observed.values()),hist,scores)


def main():
    doc=read('report')
    counts=Counter()
    print('cold',{k:audit_exam(v,[],int(k),counts) for k,v in doc['cold'].items()})
    for seed in SEEDS: audit(seed,doc['runs'][str(seed)],counts)
    print(dict(counts))


if __name__=='__main__': main()
