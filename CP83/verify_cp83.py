"""Independent reconstruction of point goals, guards and reported exam scores."""
import json
from collections import Counter
from cp83_experiment import TRAIN,EXAM,OUT,CAP,digest,fresh,rows
from psolve.b_language import execute,transform,invent,identity,chain,Invalid


def check(ok):
    if not ok:
        raise ValueError('invalid CP83 evidence')


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def verify_model(key,item,tasks):
    name=item['name']
    check(key==digest([name,item['model']]))
    s=fresh()
    model=s.a.unpack(item['model'])
    if 'proofs' not in item:
        check(not item['ok'])
        try:
            execute(s.a,s.m,model,13)
        except Invalid:
            return 0
        raise ValueError('missing certificates')
    it=iter(item['proofs'])
    vals=execute(s.a,s.m,model,13,it,True)
    check(next(it,None) is None)
    check(list(map(str,vals))==item['values'])
    check(tuple(vals[:9])==rows(tasks[name]))
    check(item['ok']==all(x==tasks[name](i) for i,x in enumerate(vals)))
    return len(item['proofs'])


def audit_snapshot(wire,row,counts):
    check(digest(wire)==row['hash'])
    s=fresh(wire)
    a,m=s.a,s.m
    check(s.save()==wire and s.generation==row['g'])
    pairs=set(invent(a,m))
    check(len(pairs)==6 and len(s.rules)==row['rules'])
    for r in s.rules:
        check(1<=len(chain(r))<=4 and set(chain(r))<=pairs)
    check(len(s.schemas())==row['schemas'])
    check([z.atom for z in s.objective()[0].args]==row['objective'])
    check(len(s.laws)==row['laws'])
    for law in s.laws:
        p,q,guards=law.args
        check(identity(m,p,q)==a.value(guards))
        counts['law records']+=1
    check(len(s.inquiries)==row['inquiries'])
    for record in s.inquiries:
        task,r,goal,z,p=record.args
        check(transform(m,r,a.value(task))[1]==a.value(z))
        if p.op:
            check(tuple(execute(a,m,p,9))==a.value(task))
    check(sum(bool(z.args[-1].op) for z in s.inquiries)==row['recovered'])
    counts['snapshots']+=1


def main():
    counts=Counter()
    tasks={k:f for _,k,f in TRAIN+EXAM}
    bank=read('proofs')
    result=read('report')
    check(fresh().save()==read('initial'))
    for key,item in bank.items():
        counts['proofs']+=verify_model(key,item,tasks)
    def audit_exam(mode,v):
        cap=CAP*(4 if mode in ('scalar','exhaustive','beam','directed4') else 1)
        check([x[0] for x in v['outcomes']]==[x[1] for x in EXAM])
        for name,status,cost,key in v['outcomes']:
            check(0<cost<=cap)
            if key:
                check(bank[key]['name']==name)
                check(status==('ok' if bank[key]['ok'] else 'wrong'))
            else:
                check(status=='miss' or (status=='cap' and cost==cap))
        check(sum(x[1]=='ok' for x in v['outcomes'])==v['score'])
        check(sum(x[2] for x in v['outcomes'])==v['cost'])
        counts['exam attempts']+=len(EXAM)
    for mode,v in result['cold'].items():
        audit_exam(mode,v)
    for seed,runs in result['studies'].items():
        for mode,study in runs.items():
            check(len(study)==5)
            for g,row in enumerate(study,1):
                audit_snapshot(read(f'{seed}-{mode}-{g}'),row,counts)
                for entry in row['history']:
                    if entry[1]:
                        check(bank[entry[2]]['name']==entry[0])
                for label,v in row.items():
                    if isinstance(v,dict):
                        audit_exam(label,v)
    print(dict(counts))


if __name__=='__main__':
    main()
