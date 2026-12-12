from profiles import *
t=time.perf_counter()
with open('input.txt','w') as out:
 for s in ['sweep5','sweep15','stress']:
    for i,(g,w,h,v,d,z) in enumerate(tasks(s)):
        f=''.join(str(y>>a&1) for y in h for a in g)
        print(s,i,len(w),len(w+v),*(w+v),f,d,z,file=out)
 for i in [6,7]:
    p,h,v,w,g,Z=json.load(open(f'witness{i}.json'))
    for j,H in enumerate([(1,3),h]):
        f=''.join(str(y>>a&1) for y in H for a in g)
        print('pair'+str(j),i,4,5+2*j,*([1]*(5+2*j)),f,i-2+2*j,5+2*j,file=out)
print(time.perf_counter()-t)
