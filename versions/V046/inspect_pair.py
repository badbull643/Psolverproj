from menu import *
for d in [6,7]:
 p,h,v,w,g,Z=json.load(open('witness%d.json'%d));g=bytes(g);w=tuple(w);v=tuple(v);h=bytes(h)
 print('task',d,[one(g,w,h,v,m) for m in range(5)])
 for i in range(4):
    print('X',i,[[prefix(a,w[1:],h,v,m) for m in range(4)] for a in split(g,i)])
 for i in range(3):
    print('Y',i,[one(g,w,a,v[1:],4) for a in split(h,i)])
 for j,a in enumerate(split(g,3)):
    print('x3',j, 'next X',[ [last(sig(b,w[2:]),h,v) for b in split(a,i)] for i in range(3)],'next Y',[[last(sig(a,w[1:]),b,v[1:]) for b in split(h,i)] for i in range(3)])
