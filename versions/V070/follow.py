from variation import *
def main():
    records=[];T=[];outputs={}
    tasks=list(generate())+list(more())
    for i,(family,t,task) in enumerate(tasks):
        name=family+'_'+str(t)
        arms=['inv','need_inv','need_degree_inv','need_root_inv']
        outputs[name]={'given':task}
        for a in arms[i%4:]+arms[:i%4]:
            start=ns();r,tim=solve(task,a);T.append([ns()-start]+tim)
            C=Counter(r['work'])
            outputs[name][a]=r
            records.append(dict(case=name,family=family,arm=a,ok=int(r['expr'] is not None),**{k:C[k] for k in 'tries intermediate indexed line_probes degree_skip forced_splits'.split()}))
    with open('extra.csv','w',newline='') as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
    for p,d in [('extra',outputs),('extra_time',T)]:open(p+'.json','w').write(json.dumps(d,sort_keys=True)+'\n')
if __name__=='__main__':main()
