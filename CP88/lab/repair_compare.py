"""Transfer a difference between accepted and rejected B scripts."""
from compare_b import compare,Arena,require
from blind import search_panel
from probe import problem
from pathlib import Path
import json

def edit(a,report,target):
    # Apply all observed replacements together, only at unchanged source sites.
    edits={a.value(row.args[0]):row.args[1:] for row in report.args[3].children}
    def visit(x,path):
        if path in edits:
            before,after=edits[path]
            require(x is before)
            return after
        if not x.children:
            return x
        return a.make(x.kind,tuple(visit(t,path+(k,)) for k,t in enumerate(x.children,1)))
    return visit(target,())

def fixture(reverse,swap):
    p=problem(reverse=reverse)
    if swap:
        p['facts'].reverse()
    return p

def main():
    a=Arena()
    rows=[]
    # A→B edit applied to C. No cold solution from D used in proposal.
    for f in (False,True):
        for s in (False,True):
            target=fixture(f,s)
            old=fixture(not f,not s)
            for axis in (0,1):
                b,c=fixture(f,not s),fixture(not f,s)
                if axis:
                    b,c=c,b
                base=search_panel(old)['program']
                failed=search_panel(b,saved=[base],cap=0)
                require(failed['program'] is None)
                winner=search_panel(b)['program']
                other=search_panel(c)['program']
                require(search_panel(target,saved=[other],cap=0)['program'] is None)
                diff=compare(a,a.datum(base),a.datum(winner))
                candidate=a.value(edit(a,diff,a.datum(other)))
                result=search_panel(target,saved=[candidate],cap=0)
                require(result['proof'])
                rows.append(dict(training=[old,b,c],rejected=base,accepted=winner,
                                 other=other,paths=[a.value(x.args[0]) for x in diff.args[3].children],
                                 target=target,result=result))
    print('transfers',len(rows),'changed positions',[len(t['paths']) for t in rows])
    path=Path(__file__).with_name('repair.json')
    data=json.dumps(rows,sort_keys=True,indent=2)+'\n'
    if path.exists():
        require(path.read_text()==data)
    else:
        path.write_text(data)
if __name__=='__main__':
    main()
