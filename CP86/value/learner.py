"""The same contrast learner chooses search orders and whether to use a learner."""
from collections import Counter, defaultdict
from induction import Arena, questions
from bridge import choice, observe, decide, probes


def preference(row, costs):
    _,x,y,c,d,_ = row
    if x != y:
        return int(y)
    if costs and x and c != d:
        return int(d<c)
    return None


def fit(a,rows,mode,encoding,examples=()):
    meter, log = Counter(), {}
    costs = mode!='wins'
    pool = None
    log['decisions'] = []
    def build(group, depth):
        nonlocal pool
        default = choice(group)
        leaf = a.atom(default)
        labels = [preference(r,costs) for r in group]
        if not depth or 0 not in labels or 1 not in labels:
            return leaf
        if pool is None:  # No up-front enumeration if there is no contrast.
            if mode in ('acquired','single'):
                pool = questions(a,4,examples,meter,log,1 if mode=='single' else 3)
            else:
                pool = probes(a,4,0 if mode=='basic' else 2,meter)
        # Full-cap successes can be lost when a question is paid. Reprice
        # both routes, including a miss at the remaining cap.
        def score(data,route):
            return sum(r[1+route] for r in data), -sum(r[3+route] for r in data)
        best = score(group,default)
        selected = None
        for p in pool:
            parts = defaultdict(list)
            for r in group:
                m = Counter()
                v = observe(p,r[0],4,m)
                meter.update(m)
                parts[v].append((r,sum(m.values())))
            if len(parts)<2:
                continue
            total = [0,0]
            branches = []
            for index,(key,part) in enumerate(sorted(parts.items()),1):
                fee = index+part[0][1]+(encoding if depth==3 else 0)
                sub = []
                for r,_ in part:
                    ok = [r[j+1] and r[j+3]+fee<=r[5] for j in (0,1)]
                    work = [min(r[j+3]+fee,r[5]) for j in (0,1)]
                    sub.append((r[0],*ok,*work,r[5]))
                    meter['reprice'] += 2
                w,c = score(sub,choice(sub))
                total[0] += w
                total[1] += c
                branches.append((key,sub))
            if tuple(total)>best:
                best,selected = tuple(total),(p,branches)
        if selected is None:
            return leaf
        p,branches = selected
        log['decisions'].append([len(group),list(score(group,default)),list(best),a.pack(p)])
        return a.call('ask',p,leaf,*(a.call('case',a.atom(v),build(sub,depth-1))
                                     for v,sub in branches))
    log['preferences'] = [sum(preference(r,costs)==i for r in rows) for i in (0,1)]
    tree = build(rows,3)
    log['fit'] = dict(meter)
    return tree, log


def select(policy, key, encoding):
    meter = Counter()
    if policy.op=='delegate':
        gate, first, second = policy.args
        branch = decide(gate,key,4,meter)
        tree = (first,second)[branch]
        meter['delegate'] += 1
    else:
        branch,tree = None,policy
    route = decide(tree,key,4,meter)
    if meter['count']:
        meter['encoding'] += encoding
    return route, branch, meter
