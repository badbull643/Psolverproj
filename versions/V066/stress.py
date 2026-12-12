"""Exploratory horizon and strong conventional control. Separate process, no freeze edits."""
import method,run
from maps import cases,action
from method import ARMS,apply
from audit import table
from collections import Counter
from pathlib import Path
from time import perf_counter_ns
import json
class Squares(method.Policy):
    def solve(self,v,oracle,C,log):
        if self.mode!='squares':return super().solve(v,oracle,C,log)
        C['io']+=2
        if not self.power:
            B=[self.step(1<<j,oracle,C) for j in range(self.n)]
            C['matrix']+=2*self.n
            for i in range(method.H.bit_length()):
                if method.H>>i&1:self.power.append(B);C['matrix']+=1
                if i+1<method.H.bit_length():B=[apply(B,x,C,'matrix') for x in B]
        for B in self.power:v=apply(B,v,C,'matrix')
        return v
    def size(self):return super().size()+(self.n-1)*len(self.power) if self.mode=='squares' else super().size()
def main():
    run.locked();run.Policy=Squares;rows=[];timing=[];obs=list(cases())
    for h in (1009,997,1024):
        run.H=method.H=h
        for a in obs:
            for kind in ('mixture','independent'):
                expected=[]
                for v in a[kind]:
                    y=v
                    for _ in range(h):y=action(a['columns'],y)
                    expected.append(y)
                for m in ARMS+('squares',):
                    tr,ts=run.play(a,kind,m);assert [x['y'] for x in tr[1:]]==expected
                    calls=sum(len(x['pairs']) for x in tr)
                    local=sum(sum(x['work'].values()) for x in tr)
                    chk=sum(x['check'] for x in tr)
                    rows.append(dict(h=h,seed=a['seed'],family=a['family'],kind=kind,arm=m,calls=calls,local=local,check=chk,slots=tr[-1]['slots'],total=100*calls+local+chk))
                    timing.append([sum(t[i] for t in ts) for i in range(3)])
    table('stress',rows)
    Path('stress_times.json').write_text(json.dumps(timing))
    for h in (1009,997,1024):
        for kind in ('mixture','independent'):
            L=[x for x in rows if x['kind']==kind and x['h']==h]
            for chk in (True,False):
                c=Counter()
                for r in L:c[r['arm']]+=r['total']-(0 if chk else r['check'])
                print(h,kind,chk,sorted(c.items(),key=lambda t:t[1])[:4])
if __name__=='__main__':main()
