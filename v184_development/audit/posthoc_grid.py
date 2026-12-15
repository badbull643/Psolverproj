"""Post-freeze diagnostic only: finite extended-grid implications of returned cuts."""
import itertools,json,collections
from pathlib import Path
from replay import val,ROOT
from v180_replay import value,term,read
from psolve import open_growth as V
nums=(-5,-2,0,1,5)
def grid(t):
    domains={'int':nums,'bool':(False,True),'pair':list(itertools.product(nums,repeat=2))}
    return itertools.product(*(domains[d['type']] for d in t['inputs']))
def main():
    jobs=read(ROOT/'cases/jobs.json');records=[];totals=collections.defaultdict(lambda:dict(cuts=0,passing=0,rows=0,violations=0))
    for j in jobs:
        t=read(ROOT/j['input'])
        for mode in V.MODES:
            base=ROOT/'results'/j['cohort']/mode/j['id']/'answer.json'
            if not base.exists():continue
            rec=read(base)
            if rec['status']!='certified_cut':continue
            c=rec['certificate']
            if mode in V.NEW:
                ds=V.validate_catalogue(dict(kind='v184_definitions',entries=c['definitions']))
                evaluate=lambda row:val(c['program'],row,ds)
            else:evaluate=lambda row:value(c['expansion'],row)
            n=bad=0;first=None
            for row in grid(t):
                env={'x'+str(i):v for i,v in enumerate(row)}
                a,b,c0=(term(t[k],env) for k in ('antecedent','alternative','conclusion'))
                l=evaluate(row)
                if (a and not l) or ((l or b) and not c0):
                    bad+=1
                    if first is None:first=dict(row=row,A=a,B=b,C=c0,L=l)
                n+=1
            records.append(dict(cohort=j['cohort'],mode=mode,id=j['id'],rows=n,violations=bad,first=first))
            g=totals[j['cohort']+'/'+mode];g['cuts']+=1;g['passing']+=int(bad==0);g['rows']+=n;g['violations']+=bad
    result=dict(note='Post-hoc finite implication diagnostic; not universal or proof of novelty; strictness not tested on replacement grid.',integer_values=nums,totals=totals,records=records)
    (ROOT/'posthoc_extended_grid.json').write_text(json.dumps(result,indent=1)+'\n')
    print(json.dumps(totals,indent=1))
if __name__=='__main__':main()
