from engine import *
t=clock();D=json.load(open('cases.json'));print('read',clock()-t)
with open('raw.jsonl','w') as log:
    for i,(s,C,b,I,w) in enumerate(D):
        R={'name':s}
        for mode in (['rank','coordinate'] if i%2 else ['coordinate','rank']):
            R[mode]=solve(C,b,I,w,mode,mode=='rank')
        if not s.startswith('e'):R['reference']=raw(C,b,I,w)
        if type(I)==list and len(I)==1 and len(span(C))==I[0].bit_count()-1 and all(not x.bit_count()%2 for x in C):
            R['discard']=discard(C,w,all(x.bit_count()==2 for x in C))
        print(json.dumps(R),file=log,flush=True)
        if i%1000==0:print(i,clock()-t,flush=True)
print('time rss',clock()-t,resource.getrusage(0).ru_maxrss)
