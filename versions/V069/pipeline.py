"""Join recorded learner outputs to the builder without passing true labels to solve."""
import time,json
from pathlib import Path
from collections import Counter
from build import solve
from verify import construction,labels
from syntax import forward
def read(name):return json.loads(Path(name+'.json').read_text())
def main():
    log=read('questions');E=read('expressions')
    C=Counter();elapsed=Counter()
    for item in read('inputs'):
        A,b=item['A'],item['b']
        t=time.perf_counter_ns();memo,_,_=forward(A,b);elapsed['setup']+=time.perf_counter_ns()-t
        for task in item['tasks']:
            case=str(item['seed'])+'_'+str(task['k'])
            for learner in ('failure','balanced'):
                rec=log[case][learner];r=rec['steps'][-1]
                if r['state']!='unique':continue
                received=r['answer']
                for arm in ('repair','reuse'):
                    t=time.perf_counter_ns();proof=solve(A,b,received,arm,memo if arm=='reuse' else None);q=time.perf_counter_ns()
                    construction(A,b,received,proof)
                    assert proof['status']=='solved'
                    elapsed[arm]+=q-t;elapsed[arm+'_checking']+=time.perf_counter_ns()-q
                    ok=labels(received)==labels(task['labels'])
                    if ok:assert json.loads(json.dumps(proof))==E[case][arm]
                    prefix=learner+'_'+arm
                    C[prefix+('_right' if ok else '_wrong')]+=1
                    if len(rec['answers'])<=12:C[prefix+('_right12' if ok else '_wrong12')]+=1
    Path('pipeline.json').write_text(json.dumps(C,sort_keys=True)+'\n')
    print(C,elapsed)
if __name__=='__main__':main()
