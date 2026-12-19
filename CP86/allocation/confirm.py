"""Follow-up only. Three disjoint panels, unchanged rules, no further fitting."""
from pathlib import Path
import random
import json
from run_allocation import CP, columns, control, search, Arena
from engine import audit


def panels(source):
    used = set(source['train']+source['test'])
    for r in map(json.loads,(CP/'value/records.jsonl').read_text().splitlines()):
        if r['name'].startswith('bool'):
            used.update(r['training']+r['dev']+r['test'])
    for r in map(json.loads,(CP/'pilot/CP87/evidence.jsonl').read_text().splitlines()):
        if r.get('n')==4:
            used.update(t for t,_,_ in r['rows'])
    for seed in (860194,860195,860196):
        rng = random.Random(seed)
        goals = []
        for _ in range(500000):
            bank = columns(4)
            for _ in range(rng.randint(5,26)):
                bank.append(65535 ^ (rng.choice(bank) & rng.choice(bank)))
            t = bank[-1]
            if t not in used and all(any((t>>i ^ t>>(i^(1<<j)))&1 for i in range(16))
                                     for j in range(4)):
                goals.append(t)
                used.add(t)
            if len(goals)==192:
                break
        if len(goals)!=192:
            raise RuntimeError('incomplete follow-up')
        yield seed,goals


def run():
    source = list(map(json.loads,Path(__file__).with_name('records.jsonl').read_text().splitlines()))
    for seed,goals in panels(source[0]):
        for record in source:
            cap = record['cap']
            log = record['fits']['shared']
            rule = Arena().unpack(log['options'][log['winner']]['rule'])
            print('seed',seed,'cap',cap)
            wins = {}
            for name in ('fifo','priority','split','separate','shared','live','tape'):
                solved = set()
                work = mixed = 0
                for t in goals:
                    if name in ('fifo','priority','split'):
                        result = control(t,cap,name)
                    else:
                        result = search(t,cap,name!='separate',rule if name=='live' else None,
                                        log['tape'] if name=='tape' else None)
                    p,c,_,_,_,joint = result
                    if c>cap or (p is not None and audit(p,4)!=t):
                        raise ValueError('follow-up')
                    if p is not None:
                        solved.add(t)
                    work += c
                    mixed += joint
                wins[name] = solved
                print(name,len(solved),work,mixed)
            a = wins['shared']
            for tag,b in [('single_union',wins['fifo']|wins['priority']),('separate',wins['separate']),
                          ('live',wins['live']),('split',wins['split'])]:
                print('shared vs',tag,'gained',len(a-b),'lost',len(b-a))


if __name__=='__main__':
    run()
