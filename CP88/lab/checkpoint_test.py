from continuation import *
from tempfile import TemporaryDirectory
import subprocess,sys

def child(path):
    s=Session.restore(json.loads(path.read_text()))
    insist(len(s.events)==53 and len(s.todo)==67)
    while s.todo:s.step()
    path.write_text(json.dumps(s.save()))

def review(s):
    a=s.a
    for i,e in enumerate(s.events):
        task,traces,edits,ans,m=e.args
        tested=set()
        for record in traces.args:
            t,accepted,detail,src,method=record.args
            insist(t not in tested)
            tested.add(t)
            ok,values=check(a,task,t,Counter())
            insist(ok==accepted.atom and a.value(detail)==values and ok==(t is ans))
            if src.atom>=0:
                insist(src.atom<i)
                pt,pl,pe,pa,_=s.events[src.atom].args
                if method.atom=='answer':insist(pa is t)
                elif method.atom=='tested':insist(any(x.args[0] is t and not x.args[1].atom for x in pl.args))
                elif method.atom=='component':insist(any(sub is t for x in pl.args for path,sub in sites(x.args[0]) if path))
                elif method.atom=='procedure':insist(any(x.args[0] is y.args[0] for x in pe.args if x.args[2].atom for y in edits.args))
                else:raise ValueError('origin')
        for edit in edits.args:
            p,g,won=edit.args
            insist(execute(a,p,s.seed,Counter()) is g)
        insist(len(tested)==a.value(m)['tests'])
        if ans is not a.atom(None):insist(ans in tested and audit(a,task,ans))

def main():
    a=Arena()
    s=Session(a,'shared',order_tasks(a,'original'))
    for _ in range(53):s.step()
    with TemporaryDirectory() as root:
        file=Path(root)/'snapshot.json'
        file.write_text(json.dumps(s.save()))
        subprocess.run([sys.executable,str(Path(__file__).resolve()),str(file)],check=True)
        state=json.loads(file.read_text())
    insist(state==readfile('continuous_state.json'))
    r=Session.restore(state)
    review(r)
    insist(r.save()==state)
    # A prior finite result on new target data must fail when one demanded output changes.
    task,_,_,ans,_=r.events[11].args
    f,y=task.args
    target=list(r.a.value(y))
    target[0]=(target[0]+1)%len(r.a.value(f))
    changed=r.a.call('fit',f,r.a.datum(tuple(target)))
    insist(not audit(r.a,changed,ans))
    # Replace a successful answer with this one under a changed task.
    e=r.events[11]
    r.events[11]=r.a.call('event',changed,*e.args[1:])
    try:Session.restore(r.save())
    except ValueError:pass
    else:raise AssertionError('accepted corrupted answer')
    print('Separate-process restart identical. All trials, positive answers, links and edits replayed. Changed target rejected.')
if __name__=='__main__':
    if len(sys.argv)>1:child(Path(sys.argv[1]))
    else:main()
