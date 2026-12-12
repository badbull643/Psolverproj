import random,json
rng=random.Random(410277)
def evolve(rule,x):
    for k in [5,3,1]:
        x=sum(((rule>>((x>>j)&7))&1)<<j for j in range(k))
    return x
tables={'eca'+str(r):[evolve(r,x) for x in range(128)] for r in range(256)}
for i in range(64):tables['rand'+str(i)]=[rng.randrange(2) for _ in range(128)]
json.dump(tables,open('tables.json','w'))
