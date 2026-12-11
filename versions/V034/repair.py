import json,itertools,time,resource
t=time.perf_counter();n,a,b=json.load(open('binary.json'))['r32_32_0']
v=[2*x+y for x,y in zip(a,b)];tables=[{0:0}]
def run():
    for k in range(1,9):
        i=(k+1)//2
        if len(tables)<=i:
            d={}
            for I in itertools.combinations(range(len(a)),i):
                z=h=0
                for j in I:z^=v[j];h|=1<<j
                d[z]=h
            tables.append(d)
        for z,h in tables[i].items():
            if z^1 in tables[k-i]:
                u=h^tables[k-i][z^1];assert u.bit_count()==k
                return u
h=run()
print([len(d) for d in tables],h,h.bit_count() if h else None,time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
json.dump(h,open('repaired.json','w'))
if h:
    from search import compile_plan,mask
    json.dump({w:compile_plan(a,b,mask(h,len(a)),True,w) for w in (1,3,len(a))},open('newplans.json','w'))
