"""CP86 value-of-information study. Write one JSON record per panel."""
import json
import random
from collections import Counter
from pathlib import Path
from learner import fit, select
from induction import Arena
from bridge import audit, attempt, choice, learn, columns
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run import panel
from sequences import (SEEDS, Research, restore, read, forecast, prefix, EXAM, FRESH,
                       trial, status, encode, CAP)


def fresh(exclude):
    rng = random.Random(860192)
    seen = set(exclude)
    out = []
    for _ in range(200000):
        bank = columns(4)
        for _ in range(rng.randint(5,26)):
            bank.append(65535 ^ (rng.choice(bank) & rng.choice(bank)))
        t = bank[-1]
        if t not in seen and all(any((t >> i ^ t >> (i ^ 1<<j)) & 1
                                     for i in range(16)) for j in range(4)):
            seen.add(t)
            out.append(t)
        if len(out)==192:
            return out
    raise ValueError('incomplete panel')


def bool_request(t, route, cap):
    p,c = attempt(4,t,route,cap)
    if p is not None and audit(p,4)!=t:
        raise ValueError('invalid forecast')
    return ('ok' if p is not None else 'miss',c,p)


def seq_request(seed):
    s = Research.load(read(seed))
    plans = [Research().plan, restore(read('revision')[str(seed)]['chosen'])]
    parents = []
    for model in s.bank:
        parents.append(forecast(model,parents))
    def request(t,j,cap):
        model,c,_ = trial(prefix(t),s.bank,plans[j],cap)
        return status(model,parents,t), c, model
    return request


def execute(tree, task, key, cap, enc, request):
    j, which, fees = select(tree,key,enc)
    charge = sum(fees.values())
    if charge>=cap:
        raise ValueError('question over budget')
    s,c,p = request(task,j,cap-charge)
    if not 0<=c<=cap-charge:
        raise ValueError('invalid cost')
    return [j,which,dict(fees),s,c,p]


def summary(out):
    return out[3]=='ok', out[4]+sum(out[2].values())


def learn_gate(a, leaves, dev, keys, enc, cap, request):
    # Learn a choice between using a learned policy and its own fallback.
    rows, replay = [], []
    for t,k in zip(dev,keys):
        outs = [execute(tree,t,k,cap,enc,request) for tree in leaves]
        replay.append(outs)
        (x,c),(y,d) = map(summary,outs)
        rows.append((k,x,y,c,d,cap))
    gate, log = fit(a,rows,'basic',enc)
    log['validation'] = replay
    return a.call('delegate',gate,*leaves), log


def experiment(name,train,dev,test,request,cap,seq=False):
    enc = 12 if seq else 0
    key = (lambda t: encode(prefix(t))) if seq else (lambda t:t)
    label = (lambda t:t[1]) if seq else (lambda t:t)
    a = Arena()
    rows, examples, raw = [],[],[]
    for t in train:
        r = [request(t,j,cap) for j in (0,1)]
        raw.append(r)
        if not seq:
            examples.extend((t,p) for s,_,p in r if s=='ok')
        rows.append((key(t),*(s=='ok' for s,_,_ in r),*(c for _,c,_ in r),cap))
    policies = {'first':a.atom(0),'second':a.atom(1),'global':a.atom(choice(rows))}
    log = {}
    old_meter,old_trace = Counter(),[]
    policies['legacy'] = learn(a,4,[r[:5] for r in rows],2,3,old_meter,old_trace)
    log['legacy'] = dict(fit=old_meter,trace=old_trace)
    for mode in ['wins','basic','priced'] + ([] if seq else ['single','acquired']):
        policies[mode], log[mode] = fit(a,rows,mode,enc,examples)
    # Both levels use exactly the same fit() routine. No refit on dev.
    for mode in (['priced'] if seq else ['priced','acquired']):
        title = 'gate_'+mode
        policies[title], log[title] = learn_gate(
            a,(policies['global'],policies[mode]),dev,list(map(key,dev)),enc,cap,request)
    # Freeze every policy before any test search. Evaluate from a new arena.
    saved = {k:a.pack(v) for k,v in policies.items()}
    results = {}
    for tag,packed in saved.items():
        tree = Arena().unpack(json.loads(json.dumps(packed)))
        results[tag] = [execute(tree,t,key(t),cap,enc,request) for t in test]
    halves = []
    for t in test:
        s,c,p = request(t,0,cap//2)
        j = 0
        if s=='miss':
            s,extra,p = request(t,1,cap-cap//2)
            c += extra
            j = 1
        halves.append([j,None,{},s,c,p])
    results['share'] = halves
    return dict(name=name,cap=cap,training=list(map(label,train)),dev=list(map(label,dev)),
                test=list(map(label,test)),observations=rows,raw=raw,log=log,
                policies=saved,outcomes=results)


def studies():
    train,dev = panel(4)
    # Exclude the earlier pilot's four-input exam as well.
    excluded = {t for r in map(json.loads,(Path(__file__).resolve().parents[1]/
                 'pilot/CP87/evidence.jsonl').read_text().splitlines())
                if r.get('n')==4 for t,_,_ in r['rows']}
    test = fresh(excluded.union(train,dev))
    for cap in (720,2880):
        yield experiment('bool'+str(cap),train,dev,test,bool_request,cap)
    for seed in SEEDS:
        yield experiment('seq'+str(seed),EXAM[:14],EXAM[14:],FRESH,seq_request(seed),CAP,True)


if __name__=='__main__':
    for r in studies():
        print(json.dumps(r,separators=(',',':')),flush=True)
