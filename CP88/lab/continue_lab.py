"""Continue an existing trusted B checkpoint with a new finite task list."""
from continuous import *
from argparse import ArgumentParser
from tempfile import NamedTemporaryFile
import os

def task_from_json(a,row):
    def parse(grid):
        n=len(grid)
        insist(n>0 and all(len(x)==n and all(type(v)==int and 0<=v<n for v in x) for x in grid))
        return tuple(map(tuple,grid))
    f=parse(row['table'])
    if row['kind']=='separate':
        value=parse(row['other'])
    else:
        insist(row['kind']=='fit')
        n=len(f)
        value=tuple(row['outputs'])
        insist(len(value)==n**3 and all(type(x)==int and 0<=x<n for x in value))
    return a.call(row['kind'],a.datum(f),a.datum(value))

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tasks',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--state',type=Path)
    parser.add_argument('--steps',type=int)
    args=parser.parse_args()
    if args.state:
        s=Session.restore(json.loads(args.state.read_text()))
    else:s=Session(Arena(),'shared',[])
    s.todo.extend(task_from_json(s.a,item) for item in json.loads(args.tasks.read_text()))
    n=len(s.todo) if args.steps is None else min(len(s.todo),args.steps)
    insist(n>=0)
    for _ in range(n):
        t=s.step()
        print(json.dumps(dict(answer=raw(t.args[3]),metrics=s.a.value(t.args[4]))))
    print('history',len(s.events),'pending',len(s.todo))
    with NamedTemporaryFile('w',dir=args.output.parent,delete=False) as temp:
        json.dump(s.save(),temp)
    os.replace(temp.name,args.output)
if __name__=='__main__':main()
