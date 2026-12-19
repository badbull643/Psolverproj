import json
from pathlib import Path
from engine import Arena, audit


def require(ok):
    if not ok:
        raise ValueError('invalid evidence')


def report(r):
    cap = r['cap']
    train,test = r['train'],r['test']
    require(len(set(train))==128 and len(set(test))==192 and not set(train)&set(test))
    print('Cap',cap)
    for tag,log in r['fits'].items():
        opts = log['options']
        require(log['winner']==max(range(len(opts)),key=lambda i:(opts[i]['wins'],-opts[i]['cost'])))
        p = Arena().unpack(opts[log['winner']]['rule'])
        print(tag,*(x.atom for x in p.args),'training work',sum(x['cost'] for x in opts),'tape',log['tape'])
    print('arm wins work fees switches resumed mixed_nodes mixed_wins schedules')
    for label,rows in r['outcome'].items():
        require(len(rows)==len(test))
        wins = spent = fees = switches = resumes = mixed = joint = 0
        schedules = set()
        for t,(p,c,f,h,m,b) in zip(test,rows):
            require(c<=cap and sum(x[1]+x[2] for x in h)==c and f==sum(x[2] for x in h))
            require(all(x[0] in (0,1) and min(x[1:3])>=0 for x in h))
            require(not b or (p is not None and m>0 and label.startswith('shared')))
            if p is not None:
                require(audit(p,4)==t)
                wins += 1
            spent += c
            fees += f
            mixed += m
            joint += b
            tape = tuple(x[0] for x in h)
            if len(h)==8:
                schedules.add(tape)
            changes = sum(x!=y for x,y in zip(tape,tape[1:]))
            switches += changes
            resumes += max(0,changes-1)
        print(label,wins,spent,fees,switches,resumes,mixed,joint,len(schedules))
    def solved(tag):
        return {t for t,x in zip(test,r['outcome'][tag]) if x[0] is not None}
    a = solved('shared_live')
    for k in ('split','shared_alternate','shared_tape','separate_live'):
        print('shared_live vs',k,'gained',len(a-solved(k)),'lost',len(solved(k)-a))


if __name__=='__main__':
    rows = list(map(json.loads,Path(__file__).with_name('records.jsonl').read_text().splitlines()))
    require([r['cap'] for r in rows]==[720,2880] and rows[0]['test']==rows[1]['test'])
    for r in rows:
        report(r)
