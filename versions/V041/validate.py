import json
from main import independent
T=json.load(open('tables.json'))
for rule in range(256):
 for x,v in enumerate(T['eca'+str(rule)]):
    def cell(t,j):
        if not t:return x>>j&1
        value=4*cell(t-1,j+1)+2*cell(t-1,j)+cell(t-1,j-1)
        return rule>>value&1
    assert cell(3,3)==v
print('32768 cone outputs matched')
for i in [6,25,78,184]:
 for w in [(1,)*7,(1,2,3,4,1,2,3)]:
    a=independent(T['eca'+str(i)],w)
    assert a==json.load(open('ties.json'))['eca'+str(i)][int(sum(w)>7)][0]
    print(i,w,a)
