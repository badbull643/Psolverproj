"""Re-evaluate B questions one bit at a time and check stored results."""
import json
from collections import Counter
from pathlib import Path
from induction import Arena
from bridge import audit


def require(x):
    if not x:
        raise ValueError('evidence mismatch')


def scalar(node, i):
    if node.kind=='atom':
        require(type(node.atom) is int and 0<=node.atom<4)
        return (i >> node.atom)&1,0
    require(node.op=='nand' and len(node.args)==2)
    (x,c),(y,d) = [scalar(t,i) for t in node.args]
    return 1-x*y,c+d+1


def replay(p, key, seq):
    charges = Counter()
    def visit(t):
        if t.kind=='atom':
            require(type(t.atom) is int and t.atom in (0,1))
            return t.atom
        require(t.op=='ask')
        probe, fallback,*cases = t.args
        charges['count'] += 1
        if probe.op=='weight':
            answer = sum(int(x) for x in bin(key)[2:])
        else:
            require(probe.op=='overlap')
            bits = [scalar(probe.args[0],i) for i in range(16)]
            answer = sum(v*((key>>i)&1) for i,(v,_) in enumerate(bits))
            charges['and'] += 1
            charges['gate'] += bits[0][1]
        for case in cases:
            charges['compare'] += 1
            require(case.op=='case')
            if case.args[0].atom == answer:
                return visit(case.args[1])
        return visit(fallback)
    branch = None
    if p.op=='delegate':
        branch = visit(p.args[0])
        charges['delegate'] += 1
        p = p.args[1+branch]
    j = visit(p)
    if seq and charges['count']:
        charges['encoding'] += 12
    return j,branch,charges


def main():
    panels = list(map(json.loads,Path(__file__).with_name('records.jsonl').read_text().splitlines()))
    require([r['name'] for r in panels]==['bool720','bool2880','seq0','seq85','seq185'])
    from study import EXAM, FRESH, Research, read, forecast, status, prefix
    for r in panels:
        seq = r['name'].startswith('seq')
        fit,dev,test = (r[t] for t in ('training','dev','test'))
        require(len(set(fit+dev+test))==len(fit+dev+test))
        require(list(map(len,(fit,dev,test)))==([14,6,16] if seq else [128,128,192]))
        require(set(r['outcomes'])==set(r['policies'])|{'share'})
        if seq:
            tasks = {t[1]:t for t in list(EXAM)+list(FRESH)}
            parents = []
            for m in Research.load(read(int(r['name'][3:]))).bank:
                parents.append(forecast(m,parents))
        def key(t):
            return sum((v&1)<<i for i,v in enumerate(prefix(tasks[t]))) if seq else t
        def check(t,row,policy=None):
            if len(row)==6:
                j,b,fees,s,c,p = row
                if policy is not None:
                    require((j,b,Counter(fees))==replay(policy,key(t),seq))
                else:
                    require(not fees and b is None)
            else:
                s,c,p = row
                fees = {}
            require(0<=c<=r['cap']-sum(fees.values()))
            if seq:
                require(status(p,parents,tasks[t])==s)
            elif p is None:
                require(s=='miss')
            else:
                require(s=='ok' and audit(p,4)==t)
        require(len(r['raw'])==len(fit))
        for t,pair in zip(fit,r['raw']):
            for row in pair:
                check(t,row)
        trees = {tag:Arena().unpack(tree) for tag,tree in r['policies'].items()}
        for tag,rows in r['outcomes'].items():
            require(len(rows)==len(test))
            for t,row in zip(test,rows):
                check(t,row,trees.get(tag))
        for tag,log in r['log'].items():
            if 'validation' in log:
                require(len(log['validation'])==len(dev))
                for t,pair in zip(dev,log['validation']):
                    check(t,pair[0],trees['global'])
                    check(t,pair[1],trees[tag[5:]])
        print(r['name'], 'checked',len(test)*len(r['outcomes']),'evaluation rows')


if __name__=='__main__':
    main()
