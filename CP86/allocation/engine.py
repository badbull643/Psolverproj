"""Suspend searches inside a Cartesian expansion, including pending vote work."""
from heapq import heappop, heappush
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge import Arena, columns, audit


class Workspace:
    def __init__(self,target,routes):
        self.target = target
        self.routes = tuple(routes)
        self.keys = columns(4)
        self.bank = {x:(i,0) for i,x in enumerate(self.keys)}
        self.queues = [[],[]]
        self.cursors = [None,None]
        self.claimed = set()
        self.pending = None
        self.mixed = 0
        self.answer = None
        self.init = 0
        self.work = [0,0]
        for i,x in enumerate(self.keys):
            if x==target:
                self.answer = i

    def publish(self,z,priority):
        order = len(self.keys) if len(self.keys)>4 else self.init
        for j in self.routes:
            heappush(self.queues[j],(-priority if j else 0,order,z))

    def advance(self,j,quota):
        if j not in self.routes or quota<0:
            raise ValueError('route or quota')
        bill = 0
        while bill<quota and self.answer is None:
            if self.pending is not None:
                z,remaining = self.pending
                charge = min(remaining,quota-bill)
                bill += charge
                if charge<remaining:
                    self.pending = z,remaining-charge
                    break
                self.pending = None
                self.publish(z,16-(z & self.target).bit_count())
                continue
            if self.init<4:
                x = self.keys[self.init]
                self.init += 1
                if 1 in self.routes:
                    self.pending = x,2
                else:
                    self.publish(x,0)
                continue
            if self.cursors[j] is None:
                queue = self.queues[j]
                while queue and queue[0][2] in self.claimed:
                    heappop(queue)
                if not queue:
                    break
                x = heappop(queue)[2]
                self.claimed.add(x)
                self.cursors[j] = x,0,len(self.keys)
            x,i,stop = self.cursors[j]
            y = self.keys[i]
            self.cursors[j] = None if i+1==stop else (x,i+1,stop)
            z = 65535 ^ (x & y)
            bill += 1
            if z in self.bank:
                continue
            left,u = self.bank[x]
            right,v = self.bank[y]
            origin = u | v | (1<<j)
            self.bank[z] = (left,right),origin
            self.keys.append(z)
            if origin==3:
                self.mixed += 1
            if z==self.target:
                self.answer = (left,right)
            elif 1 in self.routes:
                self.pending = z,2
            else:
                self.publish(z,0)
        self.work[j] += bill
        return bill


def program(a,field,op):
    return a.call('prefer',a.symbol(field),a.symbol(op))


def choose(p,spaces,delta,last):
    field,op = (x.atom for x in p.args)
    if p.op!='prefer' or op not in ('min','max'):
        raise ValueError('rule')
    def read(w,j):
        if field=='distance':
            x = w.keys[-1]
            return (x ^ w.target).bit_count()
        if field=='cursor':
            cur = w.cursors[j]
            return 0 if cur is None else cur[2]-cur[1]
        if field=='growth':
            return delta[j]
        if field=='width':
            return len(w.bank)
        if field=='pending':
            return len(w.bank)-len(w.claimed)
        raise ValueError('unknown observation')
    x,y = [read(w,j) for j,w in enumerate(spaces)]
    route = 1-last if x==y else int(y<x if op=='min' else y>x)
    # Two scalar reads, comparison, and XOR/popcount per side if requested.
    return route, 7 if field=='distance' else 3


def search(t,cap,shared,policy=None,tape=None):
    if shared:
        spaces = [Workspace(t,(0,1))]*2
    else:
        spaces = [Workspace(t,(0,)),Workspace(t,(1,))]
    delta = [0,0]
    used = fees = 0
    history = []
    quantum = cap//8
    if quantum<8 or (policy is not None and tape is not None):
        raise ValueError('allocation')
    last = 1
    for k in range(8):
        fee = 0
        if k>=2 and policy is not None:
            j,fee = choose(policy,spaces,delta,last)
        elif tape is not None:
            j = tape[k]
        else:
            j = k%2
        quota = (quantum if k<7 else cap-used)-fee
        w = spaces[j]
        before = len(w.bank)
        bill = w.advance(j,quota)
        delta[j] = len(w.bank)-before
        history.append([j,bill,fee,delta[j]])
        used += bill+fee
        fees += fee
        last = j
        if w.answer is not None:
            break
    answer = w.answer
    if used>cap or (answer is not None and audit(answer,4)!=t):
        raise ValueError('invalid result')
    mixed = shared and answer is not None and w.bank[t][1]==3
    return [answer,used,fees,history,w.mixed,bool(mixed)]
